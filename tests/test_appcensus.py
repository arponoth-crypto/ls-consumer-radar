from lsradar import appcensus


def test_keeps_only_apps_sold_in_india_since_2025():
    xml = (b'<loc>https://apps.apple.com/in/app/dhee-tuition/id6766937658</loc>'
           b'<xhtml:link href="https://apps.apple.com/in/app/dhee-tuition/id6766937658" />'
           b'<loc>https://apps.apple.com/tr/app/dialign/id6834479564?l=tr</loc>'
           b'<loc>https://apps.apple.com/in/app/facebook/id284882215</loc>')
    assert appcensus.india_ids(xml) == {6766937658}


def test_seller_must_be_an_indian_private_company():
    assert appcensus.is_indian_company("TSI Labs Private Limited")
    assert appcensus.is_indian_company("Eatqwikly Pvt. Ltd.")
    assert not appcensus.is_indian_company("Meta Platforms, Inc.")
    assert not appcensus.is_indian_company("Acme (Private) Limited")
    assert not appcensus.is_indian_company(None)


def test_row_is_flat_and_short():
    r = appcensus.row({"trackId": 1, "trackName": "Dhee", "sellerName": "TSI Labs Private Limited", "releaseDate": "2026-05-14T07:00:00Z",
                       "averageUserRating": 4.83, "languageCodesISO2A": ["EN", "HI"], "description": "a\n\nb " * 400})
    assert r["released"] == "2026-05-14" and r["stars"] == 4.8 and r["languages"] == "EN HI" and len(r["description"]) <= 400
    assert list(r) == appcensus.FIELDS


def test_older_window_and_play_packages():
    from lsradar import playlist

    xml = b'<loc>https://apps.apple.com/in/app/slikk/id6504000000</loc><loc>https://apps.apple.com/in/app/dhee/id6766937658</loc>'
    assert appcensus.india_ids(xml, appcensus.YEARS["2023"]) == {6504000000}
    page = b'<loc>https://play.google.com/store/apps/details?id=com.snabbit.customer&amp;hl=en</loc><loc>https://play.google.com/store/books/details?id=abc</loc>'
    assert playlist.packages(page) == {b"com.snabbit.customer"}
