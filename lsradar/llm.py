"""Thin wrapper around the Claude API: forced tool use for structured output,
prompt caching on the system prompt, optional Batch API, and a token budget."""
from __future__ import annotations

import hashlib
import json
import logging
import time
from collections import defaultdict
from typing import TypeVar

from pydantic import BaseModel, ValidationError

log = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class BudgetExceeded(RuntimeError):
    pass


def inline_schema(model: type[BaseModel]) -> dict:
    """Pydantic JSON schema with every $ref expanded, so the tool schema is self-contained."""
    schema = model.model_json_schema()
    defs = schema.pop("$defs", {})

    def expand(node):
        if isinstance(node, dict):
            if "$ref" in node:
                return expand(dict(defs[node["$ref"].split("/")[-1]]))
            return {k: expand(v) for k, v in node.items()}
        if isinstance(node, list):
            return [expand(x) for x in node]
        return node

    return expand(schema)


class LLM:
    def __init__(self, settings):
        self.cfg = settings.config
        self.client = None
        if settings.anthropic_key:
            import anthropic

            self.client = anthropic.Anthropic(api_key=settings.anthropic_key, max_retries=3)
        self.usage: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        self.use_temperature = True

    @property
    def enabled(self) -> bool:
        return self.client is not None

    # ---- budget and usage -------------------------------------------------
    def _totals(self) -> tuple[float, float]:
        i = sum(u["input"] + u["cache_write"] + u["cache_read"] for u in self.usage.values())
        o = sum(u["output"] for u in self.usage.values())
        return i, o

    def check_budget(self) -> None:
        b = self.cfg.get("budget", {})
        spent = self.cost_estimate()
        if spent >= b.get("max_cost_usd", float("inf")):
            raise BudgetExceeded(f"run budget reached (about ${spent:.2f} spent)")
        i, o = self._totals()
        if i >= b.get("max_input_tokens", float("inf")) or o >= b.get("max_output_tokens", float("inf")):
            raise BudgetExceeded(f"token budget reached ({i:.0f} in, {o:.0f} out)")

    def _record(self, model: str, usage, batch: bool = False) -> None:
        u = self.usage[model + (" (batch)" if batch else "")]
        u["input"] += getattr(usage, "input_tokens", 0) or 0
        u["output"] += getattr(usage, "output_tokens", 0) or 0
        u["cache_write"] += getattr(usage, "cache_creation_input_tokens", 0) or 0
        u["cache_read"] += getattr(usage, "cache_read_input_tokens", 0) or 0
        u["calls"] += 1

    def cost_estimate(self) -> float:
        prices = self.cfg.get("prices", {})
        total = 0.0
        for name, u in self.usage.items():
            model = name.replace(" (batch)", "")
            p = prices.get(model, {"input": 0, "output": 0})
            c = (u["input"] * p["input"] + u["cache_write"] * p["input"] * 1.25
                 + u["cache_read"] * p["input"] * 0.1 + u["output"] * p["output"]) / 1e6
            total += c * (0.5 if name.endswith("(batch)") else 1)
        return round(total, 4)

    def usage_report(self) -> dict:
        return {"by_model": {k: dict(v) for k, v in self.usage.items()}, "cost_usd_estimate": self.cost_estimate()}

    # ---- requests ---------------------------------------------------------
    @staticmethod
    def prompt_hash(system: str, schema: type[BaseModel]) -> str:
        blob = system + json.dumps(schema.model_json_schema(), sort_keys=True)
        return hashlib.sha256(blob.encode()).hexdigest()[:10]

    def _params(self, model: str, system: str, user: str, schema: type[BaseModel], max_tokens: int) -> dict:
        params = {
            "model": model,
            "max_tokens": max_tokens,
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": user}],
            "tools": [{
                "name": "record",
                "description": "Record the structured result. Always call this tool.",
                "input_schema": inline_schema(schema),
            }],
            "tool_choice": {"type": "tool", "name": "record"},
        }
        if self.use_temperature:
            params["temperature"] = 0
        return params

    @staticmethod
    def _parse(message, schema: type[T]) -> T:
        for block in message.content:
            if getattr(block, "type", None) == "tool_use":
                return schema.model_validate(block.input)
        raise ValueError("no tool_use block in response")

    def call(self, model: str, system: str, user: str, schema: type[T], max_tokens: int = 1024) -> T | None:
        """One structured call, retried once if the output doesn't fit the schema."""
        if not self.enabled:
            return None
        self.check_budget()
        import anthropic

        for attempt in range(2):
            try:
                msg = self.client.messages.create(**self._params(model, system, user, schema, max_tokens))
            except anthropic.BadRequestError as e:
                if self.use_temperature and "temperature" in str(e).lower():
                    self.use_temperature = False
                    continue
                log.error("Claude rejected the request: %s", e)
                return None
            except anthropic.APIError as e:
                log.error("Claude API error: %s", e)
                return None
            self._record(model, msg.usage)
            try:
                return self._parse(msg, schema)
            except (ValidationError, ValueError) as e:
                log.warning("output did not fit %s (%s); retrying once", schema.__name__, str(e)[:200])
                user = user + f"\n\nYour previous answer failed validation: {str(e)[:500]}. Call the tool again with valid fields."
        return None

    def many(self, requests: list[dict], fallback_limit: int = 10) -> dict[str, BaseModel]:
        """Run many structured requests. Each request: custom_id, model, system, user, schema, max_tokens.
        Uses the Batch API when enabled; requests are assumed to be in priority order."""
        if not self.enabled or not requests:
            return {}
        if not self.cfg.get("use_batch", True) or len(requests) < 3:
            return self._sequential(requests)
        try:
            return self._batch(requests, fallback_limit)
        except Exception as e:  # noqa: BLE001 - any batch failure falls back to normal calls
            log.warning("batch failed (%s); using normal calls for the top %s", e, fallback_limit)
            return self._sequential(requests[:fallback_limit])

    def _sequential(self, requests: list[dict]) -> dict[str, BaseModel]:
        """Normal calls, a few at a time. The SDK retries 429s with backoff."""
        from concurrent.futures import ThreadPoolExecutor

        out: dict[str, BaseModel] = {}
        stop = False

        def one(r):
            nonlocal stop
            if stop:
                return r["custom_id"], None
            try:
                return r["custom_id"], self.call(r["model"], r["system"], r["user"], r["schema"], r.get("max_tokens", 1024))
            except BudgetExceeded as e:
                if not stop:
                    log.warning("%s; skipping the remaining requests", e)
                stop = True
                return r["custom_id"], None

        with ThreadPoolExecutor(max_workers=max(1, int(self.cfg.get("llm_workers", 4)))) as pool:
            for cid, res in pool.map(one, requests):
                if res is not None:
                    out[cid] = res
        return out

    def _batch(self, requests: list[dict], fallback_limit: int) -> dict[str, BaseModel]:
        self.check_budget()
        by_id = {r["custom_id"]: r for r in requests}
        batch = self.client.messages.batches.create(requests=[
            {"custom_id": r["custom_id"], "params": self._params(r["model"], r["system"], r["user"], r["schema"], r.get("max_tokens", 1024))}
            for r in requests
        ])
        log.info("submitted batch %s with %s requests", batch.id, len(requests))
        deadline = time.time() + 60 * self.cfg.get("batch_wait_minutes", 50)
        while time.time() < deadline:
            batch = self.client.messages.batches.retrieve(batch.id)
            if batch.processing_status == "ended":
                break
            time.sleep(30)
        out: dict[str, BaseModel] = {}
        if batch.processing_status != "ended":
            log.warning("batch %s still running; cancelling and scoring the top %s directly", batch.id, fallback_limit)
            try:
                self.client.messages.batches.cancel(batch.id)
            except Exception:  # noqa: BLE001
                pass
            return self._sequential(requests[:fallback_limit])
        for entry in self.client.messages.batches.results(batch.id):
            r = by_id.get(entry.custom_id)
            if r is None or entry.result.type != "succeeded":
                continue
            msg = entry.result.message
            self._record(r["model"], msg.usage, batch=True)
            try:
                out[entry.custom_id] = self._parse(msg, r["schema"])
            except (ValidationError, ValueError):
                pass
        missing = [r for r in requests if r["custom_id"] not in out][:fallback_limit]
        if missing:
            log.info("retrying %s failed batch items directly", len(missing))
            out.update(self._sequential(missing))
        return out
