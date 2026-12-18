# osint/Every Clue Counts

*Shaastra CTF Prelims Round 2 - 210 solves / 140 points*

> During a routine background verification, an investigator recovered a partial transcription of a retail receipt from a suspect's cloud backup. The store name, logo, address, barcode, date and payment details are all missing - only the transaction footer and item list survived.
> 
> The suspect claims they were out of the country on the day of purchase, and that they went to "some mall".
> 
> Receipt fragment:
> 
> ```
> Expect More. Pay Less
> Rec#: 0-1375-0044-9281
> Items: Winter Gloves, Lip Balm, Deep Moisturizer
> ```
> 
> Using only what's on the receipt, find exactly where this transaction took place.

**Flag format:** `Shaastra{NAME_OF_THE_MALL} - official name of the mall, uppercase, spaces as underscores, no locality name (e.g. Shaastra{PHOENIX_MARKETCITY}).`
