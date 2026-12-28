# How the basket was chosen

The analysis follows a basket of 24 items. They were chosen and fixed on 2026-12-17, before
any price was analysed. This page explains how.

- `basket.csv` lists the 24 items, with the coverage figures behind each choice.
- `basket_qualifying_unselected.csv` lists the 284 items that passed every test but were
  not needed.
- `notebooks/03_basket_selection.ipynb` produces both files.

## Chosen on coverage, never on prices

Items were chosen only on how widely and how steadily they are recorded: in how many
premises, in how many states and in how many months. No price, price spread or price trend
was used at any step.

This matters for what comes next. If items were picked because their prices vary a lot, a
finding that "these prices vary a lot" would come from the selection, not from the data.

## The four tests

The window is 2023-07 to 2025-06, 24 months. 523 items appear in it and in the item lookup.
The tests run in this order:

| Test | Rule | Pass on its own | Pass with the tests before it |
|---|---|---:|---:|
| S1 premises | At least 100 premises in the median month | 447 | 447 |
| S2 states | Recorded in all 16 states over the window, and in at least 15 states in the median month | 341 | 340 |
| S3 months | Recorded in all 24 months | 455 | 308 |
| S4 unit | One unit of measure per item, so prices compare like with like | 523 | 308 |

308 items pass all four. "Median month" is the median of an item's monthly counts over the
months in which it was recorded: at least half of those months have that count or more, and
at least half have it or less. A month with no record is left out, not counted as zero. That
concerns 68 of the 523 items, and test S3 removes all of them. The reason for using the
median month is in the section on the August 2024 gap below.

## Four items from each item group

The item lookup has 8 item groups. Two of them have no item that passes the four tests,
so the basket cannot cover them:

- BARANGAN KEDAI SERBANEKA (convenience-store goods)
- MAKANAN SIAP MASAK (ready-cooked food)

The other 6 groups each get 4 places, which makes 24 items:

| Item group | Eligible items | In the basket |
|---|---:|---:|
| BARANGAN BERBUNGKUS (packaged goods) | 128 | 4 |
| BARANGAN SEGAR (fresh goods) | 97 | 4 |
| MINUMAN (drinks) | 27 | 4 |
| PRODUK KEBERSIHAN (cleaning and personal care) | 22 | 4 |
| BARANGAN KERING (dry goods) | 18 | 4 |
| SUSU DAN BARANGAN BAYI (milk and baby products) | 16 | 4 |

**Equal places, not places by size.** This is a deliberate choice. Places by size would
give packaged and fresh goods nearly three quarters of the basket (225 of the 308 eligible
items), and a result could then reflect one kind of product while reading as a general one. Equal places put every group in the basket. The
cost is that the largest groups are under-represented compared with their share of the
pool.

**Spread across categories.** Inside a group, items are ranked by their median-month
premise count, highest first; a tie goes to the lower item code. The group takes the top
item of each category first, with categories ordered by that item's count, then the second
item of each category, and so on. Packaged, dry and fresh goods have enough categories to
fill their 4 places with 4 different categories. Drinks, cleaning and personal care, and
milk and baby products have only 2 eligible categories each, so they take 2 items from
each.

**One pack size per product.** Going down that order, an item is skipped when it is the
same product as an item already picked in its group, and the next item is taken. Two items
count as the same product when their names match after removing anything in brackets and
any trailing " - ..." suffix. Two items were skipped, both in drinks:

| Skipped item | Pack | Same product as | Replaced by |
|---|---|---|---|
| 1637 MILO (PAKET) | 1kg | 1636 MILO (PAKET), 400 g | 2019 NESCAFE 3 IN 1 ORIGINAL (AROMATIC & BALANCED) |
| 228 COCA COLA (BOTOL) | 1.5 liter | 1507 COCA COLA (TIN), 320 ml | 235 JUS OREN PEEL FRESH (MARIGOLD) |

This is why two drinks have `selection_rank` 5 and 6. Every group still filled its 4
places.

**Look-alike pairs that stay.** Four pairs share a first word but are different
products, so the rule keeps them: the two NESTLE CERELAC baby cereals, DUTCH LADY 123 and
456, COLGATE and DARLIE toothpaste, and AJAX and MR MUSCLE cleaners.

## The basket

Every item below is recorded in all 16 states over the window, in 16 states in its median
month, and in all 24 months.

| Group | Code | Item | Category | Unit | Median premises | Rank |
|---|---:|---|---|---|---:|---:|
| BARANGAN BERBUNGKUS | 1572 | SERBUK KARI DAGING BABAS | REMPAH RATUS (BERBUNGKUS) | 250 g | 1,427.0 | 1 |
| BARANGAN BERBUNGKUS | 1976 | MAGGI MI SEGERA PERISA KARI | MI SEGERA | 5 X 79g | 1,368.0 | 2 |
| BARANGAN BERBUNGKUS | 1591 | TEPUNG BERAS (PELBAGAI JENAMA) | TEPUNG | 500 g | 1,346.5 | 3 |
| BARANGAN BERBUNGKUS | 1097 | SOS CILI MAGGI | KICAP DAN SOS | 500 g | 1,324.5 | 4 |
| BARANGAN KERING | 129 | BAWANG BESAR KUNING/HOLLAND | BAWANG | 1kg | 1,386.5 | 1 |
| BARANGAN KERING | 1131 | UBI KENTANG IMPORT (CHINA) | UBI KENTANG | 1kg | 1,218.5 | 2 |
| BARANGAN KERING | 368 | KACANG TANAH (IMPORT) | KACANG | 1kg | 1,182.0 | 3 |
| BARANGAN KERING | 1899 | CILI KERING KERINTING (BERTANGKAI/TIDAK BERTANGKAI) | CILI KERING | 1kg | 947.0 | 4 |
| BARANGAN SEGAR | 95 | HALIA BASAH (TUA) | SAYUR-SAYURAN | 1kg | 1,337.0 | 1 |
| BARANGAN SEGAR | 1928 | LIMAU KASTURI | BUAH-BUAHAN | 1kg | 1,126.5 | 2 |
| BARANGAN SEGAR | 1 | AYAM BERSIH - STANDARD | AYAM | 1kg | 904.5 | 3 |
| BARANGAN SEGAR | 47 | IKAN CENCARU (ANTARA 4 HINGGA 6 EKOR SEKILOGRAM) | BAHAN LAUT | 1kg | 879.0 | 4 |
| MINUMAN | 1636 | MILO (PAKET) | BAHAN-BAHAN MINUMAN | 400 g | 1,144.5 | 1 |
| MINUMAN | 1507 | COCA COLA (TIN) | TERSEDIA MINUM | 320 ml | 792.5 | 2 |
| MINUMAN | 2019 | NESCAFE 3 IN 1 ORIGINAL (AROMATIC & BALANCED) | BAHAN-BAHAN MINUMAN | 25 x 18g | 913.0 | 5 |
| MINUMAN | 235 | JUS OREN PEEL FRESH (MARIGOLD) | TERSEDIA MINUM | 1 liter | 650.0 | 6 |
| PRODUK KEBERSIHAN | 2000 | PENCUCI PELBAGAI GUNA AJAX FABULOSO (LAVENDER) | PENJAGAAN RUMAH | 2 liter | 857.0 | 1 |
| PRODUK KEBERSIHAN | 292 | UBAT GIGI COLGATE (PUDINA SEGAR) | PENJAGAAN DIRI | 250 g | 811.0 | 2 |
| PRODUK KEBERSIHAN | 293 | UBAT GIGI DARLIE DOUBLE ACTION (PUDINA ASLI) | PENJAGAAN DIRI | 250 g | 736.5 | 3 |
| PRODUK KEBERSIHAN | 1999 | PENCUCI PELBAGAI GUNA MR MUSCLE (LAVENDER) | PENJAGAAN RUMAH | 2 liter | 694.5 | 4 |
| SUSU DAN BARANGAN BAYI | 2010 | DUTCH LADY 456 (PELBAGAI PERISA) | SUSU BAYI | 850g | 1,035.5 | 1 |
| SUSU DAN BARANGAN BAYI | 1145 | NESTLE CERELAC BERAS - TIN | MAKANAN BAYI | 500 g | 920.5 | 2 |
| SUSU DAN BARANGAN BAYI | 2009 | DUTCH LADY 123 (PELBAGAI PERISA) | SUSU BAYI | 850g | 1,026.5 | 3 |
| SUSU DAN BARANGAN BAYI | 1629 | NESTLE CERELAC BERAS MERAH & SUSU - TIN | MAKANAN BAYI | 350 g | 895.5 | 4 |

## The August 2024 survey gap

In 2024-08 two groups were surveyed at far fewer premises than usual: drinks at 28
premises against a median month of 1,406, and cleaning and personal care at 24 against
1,331.5. This is a gap in the publisher's survey, not a price event. It is recorded in
`data/outputs/source_gaps.csv`.

This gap is why tests S1 and S2 use the median month. Measured on each item's worst month
with the same thresholds, none of the 27 eligible drinks and none of the 22 eligible
cleaning and personal care items would pass, and the basket would lose 2 of its 6 groups.

The trade-off: an item can pass even though its coverage collapses for one month. That is
acceptable because the gap is stated here, and the price analysis treats 2024-08 as missing
for these two groups.

## If the basket changes

The basket is fixed. Notebook 03 enforces this: if a later run would pick different items,
it stops instead of overwriting `basket.csv`. Any change must be recorded on this page with
its reason, and every result that depends on the basket must be re-run.

Source: PriceCatcher, Ministry of Domestic Trade (KPDN) and Department of Statistics
Malaysia (DOSM), licensed under CC BY 4.0.
