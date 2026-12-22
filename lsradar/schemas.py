"""Shapes of everything Claude returns. Off-vocabulary values are coerced, not trusted."""
from __future__ import annotations

from pydantic import BaseModel, Field, field_validator

from . import vocab


def _in(v, allowed: list[str], default: str) -> str:
    v = (v or "").strip().lower().replace("-", "_").replace(" ", "_")
    return v if v in allowed else default


class Tags(BaseModel):
    segments: list[str] = Field(default_factory=list, description=f"Up to 3 of: {', '.join(vocab.SEGMENTS)}")
    model_type: str = Field("platform", description=f"One of: {', '.join(vocab.MODEL_TYPES)}")
    audience: list[str] = Field(default_factory=list, description=f"Up to 3 of: {', '.join(vocab.AUDIENCES)}")
    ai_role: str = Field("none", description="product, feature or none")

    @field_validator("segments")
    @classmethod
    def _seg(cls, v):
        return [s for s in (_in(x, vocab.SEGMENTS, "") for x in v) if s][:3]

    @field_validator("audience")
    @classmethod
    def _aud(cls, v):
        return [s for s in (_in(x, vocab.AUDIENCES, "") for x in v) if s][:3]

    @field_validator("model_type")
    @classmethod
    def _model(cls, v):
        return _in(v, vocab.MODEL_TYPES, "platform")

    @field_validator("ai_role")
    @classmethod
    def _ai(cls, v):
        return _in(v, vocab.AI_ROLES, "none")


class Triage(BaseModel):
    is_indian: bool | None = Field(None, description="Founded and based in India? null if unclear")
    is_consumer: bool = Field(description="Sells mainly to consumers (B2C or B2B2C)?")
    kind: str = Field(description=f"One of: {', '.join(vocab.KINDS)}")
    stage_guess: str = Field(description=f"One of: {', '.join(vocab.STAGES)}")
    one_line: str = Field(description="What it does, in under 15 words")
    tags: Tags
    reason: str = Field(description="One sentence on the kind and stage calls")

    @field_validator("kind")
    @classmethod
    def _kind(cls, v):
        return _in(v, vocab.KINDS, "other")

    @field_validator("stage_guess")
    @classmethod
    def _stage(cls, v):
        return _in(v, vocab.STAGES, "unknown")


class FundingEvent(BaseModel):
    is_funding_round: bool = Field(description="Does the headline report a startup raising money?")
    company: str | None = None
    what_it_does: str | None = None
    round: str | None = Field(None, description="pre-seed, seed, pre-Series A, Series A, ... or null")
    amount_usd: float | None = Field(None, description="Amount in USD; convert Rs crore at 1 Cr = $115,000 if only rupees are given")
    investors: list[str] = Field(default_factory=list)
    is_indian_consumer: bool = Field(False, description="An Indian startup selling mainly to consumers?")


class Fact(BaseModel):
    fact: str
    source_url: str | None = None


class Founder(BaseModel):
    name: str
    background: str = Field(description="Past roles and companies, in one line")
    founder_type: str = Field(description=f"One of: {', '.join(vocab.FOUNDER_TYPES)}")
    source_url: str | None = None

    @field_validator("founder_type")
    @classmethod
    def _ft(cls, v):
        return _in(v, vocab.FOUNDER_TYPES, "unknown")


class RoundFact(BaseModel):
    round: str | None = None
    amount_usd: float | None = None
    date: str | None = Field(None, description="YYYY-MM or YYYY-MM-DD")
    lead: str | None = None
    investors: list[str] = Field(default_factory=list)
    source_url: str | None = None


class Enrichment(BaseModel):
    founders: list[Founder] = Field(default_factory=list)
    rounds: list[RoundFact] = Field(default_factory=list, description="All rounds found, newest first")
    traction_facts: list[Fact] = Field(default_factory=list, description="Users, paying users, revenue, growth, with dates")
    is_brand: bool = Field(False, description="Is it mainly a consumer product brand (D2C)?")
    community_note: str | None = Field(None, description="What Reddit or forum posts say, in one line, if any")


class CriterionScore(BaseModel):
    key: str
    points: float
    evidence: str = Field(description="One line, citing the fact used")
    source_url: str | None = None


class Score(BaseModel):
    criteria: list[CriterionScore]
    nearest_deal: str = Field(description="Name of the closest past Lightspeed deal")
    nearest_reason: str = Field(description="Under 20 words: why it resembles that deal")
    confidence: str = Field(description="low, medium or high")

    @field_validator("confidence")
    @classmethod
    def _conf(cls, v):
        return _in(v, ["low", "medium", "high"], "low")


class RedFlag(BaseModel):
    flag: str
    count: int = 0
    quote: str | None = Field(None, description="A short quote, under 15 words")


class ReviewNote(BaseModel):
    who_pays: str = Field(description="What people pay for, or 'no sign of paying users'")
    why_return: str = Field(description="Why people come back, in one or two lines")
    red_flags: list[RedFlag] = Field(default_factory=list)
    sample_size: int = 0
