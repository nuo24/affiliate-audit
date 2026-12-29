# Affiliate tracking audit

A link can have a tracking parameter and still send credit to an unexpected account. This offline Python check compares parameter values across a storefront and groups repeated placements by destination.

## Reproduce the example

```sh
python3 audit_catalog.py sample.html --review
python3 -m unittest
```

The fictional example contains four placements and three distinct destinations. One placement uses a secondary code and one is missing a code. Both appear in the review list. The tool does not change links or visit a partner site.

## How it works

1. Parse JSON arrays from a saved HTML snapshot without executing JavaScript.
2. Separate missing, blank and repeated parameters from single values.
3. Use the most frequent code as a comparison point. A tie requires manual review.
4. Count placements and distinct destination host/item pairs separately. Return positions for follow-up without printing affiliate codes.

This implementation expects two storefront arrays named MEN and GIRLS. Each item has a link containing affcode and a nested url with an itemID. Adapt those names to a different storefront.

## Field result

In one catalog export, all 5,755 placements had tracking codes. The value check flagged four placements across three destinations for review. A secondary code may be intentional. Confirm the partner agreement and order-level data before attributing any revenue impact.

Keep real exports under the ignored private/ directory. Only synthetic records are included.
