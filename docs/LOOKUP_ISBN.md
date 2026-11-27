# Lookup by ISBN

FormCite can turn an ISBN into a book record. The code is `backend/app/lookup/isbn.py` with its helpers `isbn_digits.py` (check digits) and `isbn_map.py` (the catalogue answer to CSL-JSON). The module follows the lookup contract: `KIND = "isbn"`, `SERVICES = ("openlibrary",)`, `clean(value)` and `fetch(value)`.

Nothing is fetched unless a person or an agent asks for that ISBN. `clean` never touches the network.

## Sources

Every fact below comes from these pages, fetched on 2026-11-27:

- International ISBN Agency, *ISBN Users' Manual*, International Edition, 7th edition (2017), sections 5.1 (prefix element) and 5.5 (check digit), and Appendix 1 (check digit calculation): https://www.isbn-international.org/sites/default/files/ISBN%20International%20Users%20Manual%20-%207th%20edition_absolutely_final.docx
- International ISBN Agency, *ISBN Users' Manual*, 6th edition (2012), section 4.1 and Appendix 1, which say the same: https://www.isbn-international.org/sites/default/files/ISBN%20Manual%202012%20-corr.pdf
- Eric W. Weisstein, "ISBN", Wolfram MathWorld (last updated 25 November 2026), the independent second source for both check digits and for the ISBN-10 to ISBN-13 conversion: https://mathworld.wolfram.com/ISBN.html
- Open Library, "Open Library Books API": https://openlibrary.org/dev/docs/api/books
- Open Library, "Developer Center / APIs", the usage rules and rate limits: https://openlibrary.org/developers/api

## Check digits

`clean` strips an `ISBN`, `ISBN-10` or `ISBN-13` prefix (with or without a colon), spaces and hyphens, and reads a lower-case `x` as `X`. What is left must be 10 characters (nine digits, then a digit or `X`) or 13 digits.

- **ISBN-13.** The first element is the prefix made available by GS1; the manual names 978 and 979 (section 5.1). Each of the first 12 digits is multiplied alternately by 1 and 3; the check digit is 10 minus the remainder of the sum divided by 10, and 0 when that remainder is 0 (Appendix 1). MathWorld gives the same rule. A 13-digit value that starts with neither 978 nor 979 is refused.
- **ISBN-10.** The first nine digits are weighted 10 down to 2; the check digit makes the weighted sum of all ten a multiple of 11, and the value 10 is written `X` (MathWorld). The agency's current manuals describe only the 13-digit ISBN, so for this rule MathWorld is the one fetched source; its worked examples (`0-306-40615-2`, `0-309-09657-X`) give the same digits as `clean`.
- **Conversion.** A valid ISBN-10 becomes an ISBN-13 by putting 978 in front of its first nine digits and computing a new check digit (MathWorld). The canonical form FormCite keeps is these 13 digits, with no hyphens.
- **Hyphens are not added back.** Placing them needs the agency's table of registration group and registrant ranges, and FormCite does not guess them.

A wrong check digit is refused with a sentence that names it, for example: `'978-0-14-032872-2' is not a valid ISBN-13: its check digit is 2, but the first twelve digits need 1`.
