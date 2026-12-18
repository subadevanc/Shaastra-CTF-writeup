# Every Clue Counts - OSINT

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{900_NICOLLET_MALL}`

All I got was a torn receipt:

```
Expect More. Pay Less

Rec#: 0-1375-0044-9281

Items: Winter Gloves, Lip Balm, Deep Moisturizer
```

and the task: find exactly where it was bought and give the mall name.

## Working the clues

- **"Expect More. Pay Less."** is Target's slogan, so the store is **Target**.
- Target receipt numbers embed the **store number** - here the second segment,
  `1375`. Target's store locator takes the number directly in the URL:

```bash
curl -sL 'https://www.target.com/sl/-/1375'
```

It redirects to the store page for store 1375:

```
Canonical: https://www.target.com/sl/mpls-nicollet-mall/1375
Name:      Target Mpls Nicollet Mall Store, Minneapolis, MN
Address:   900 Nicollet Mall, Minneapolis, MN 55403-2530
```

- The address is **900 Nicollet Mall** in downtown Minneapolis. (Winter gloves +
  lip balm + moisturiser is a very Minneapolis-in-winter basket, which is a nice
  sanity check.)

Street number + mall name gives the answer:

```
Shaastra{900_NICOLLET_MALL}
```

One-liner in [`solve.sh`](solve.sh).
