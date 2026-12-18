# Every Clue Counts — Write-up

- **Category:** OSINT
- **Points:** 200
- **Challenge ID:** `every-clue-counts`
- **Flag:** `Shaastra{900_NICOLLET_MALL}`

## Challenge

Only the following fragment of a Target receipt survived:

> Expect More. Pay Less
>
> Rec#: 0-1375-0044-9281
>
> Items: Winter Gloves, Lip Balm, Deep Moisturizer

The task was to determine exactly where the transaction took place and submit the mall name.

## Solution

### 1. Identify the store from the slogan

`Expect More. Pay Less.` is Target's slogan. This identifies the retailer as **Target**.

### 2. Decode the receipt/store number

The receipt number:

```
0-1375-0044-9281
```

contains the Target store number `1375` in the second segment. Target store locator pages use the store number directly:

- `https://www.target.com/sl/-/1375` redirects to the store page for store 1375:
  - Canonical URL: `https://www.target.com/sl/mpls-nicollet-mall/1375`
  - Store name: `Target Mpls Nicollet Mall Store, Minneapolis, MN`
  - Address: `900 Nicollet Mall, Minneapolis, MN 55403-2530`

### 3. Determine the mall name

The store is located at **900 Nicollet Mall** in Minneapolis. Nicollet Mall is the shopping/transit mall in downtown Minneapolis. Combining the street number with the mall name gives the required answer:

```
900_NICOLLET_MALL
```

The item list (Winter Gloves, Lip Balm, Deep Moisturizer) is consistent with a winter purchase in Minneapolis and serves as supporting context.

## Final Flag

```
Shaastra{900_NICOLLET_MALL}
```
