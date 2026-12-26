"""Writes testdata/filters.txt with ldap3: a filter, a tab and its bytes."""

import pathlib
import random

from ldap3.operation.search import compile_filter, parse_filter
from ldap3.utils.asn1 import encode

FIXED = [
    "(cn=Babs Jensen)", "(!(cn=Tim Howes))",
    "(&(objectClass=Person)(|(sn=Jensen)(cn=Babs J*)))",
    "(o=univ*of*mich*)", "(seeAlso=)",
    "(cn:caseExactMatch:=Fred Flintstone)",
    "(cn:=Betty Rubble)", "(sn:dn:2.4.6.8.10:=Barney Rubble)",
    "(o:dn:=Ace Industry)", "(:1.2.3:=Wilma Flintstone)",
    "(:dn:2.4.6.8.10:=Dino)",
    "(o=Parens R Us \\28for all your parenthetical needs\\29)",
    "(cn=*\\2A*)", "(filename=C:\\5cMyFile)", "(bin=\\00\\00\\00\\04)",
    "(sn=Lu\\c4\\8di\\c4\\87)", "(1.3.6.1.4.1.1466.0=\\04\\02\\48\\69)",
    "(mail=*)", "(age>=20)", "(age<=70)", "(cn~=ann)",
    "(cn;lang-it=città)",
]


def leaf(rng):
    names = ["cn", "uid", "mail", "ou", "memberOf", "userAccountControl"]
    name = rng.choice(names)
    # ldap3 drops blanks at both ends of a value, so there are none.
    word = lambda: "a" + "".join(
        rng.choice("abc xyz.@,-\u00e9") for _ in range(rng.randint(1, 60))
    ) + "z"
    kind = rng.randint(0, 5)
    if kind == 0:
        return f"({name}=*)"
    if kind == 1:
        parts = [word() for _ in range(rng.randint(1, 4))]
        return f"({name}={rng.choice(['', '*'])}{'*'.join(parts)}*)"
    if kind == 2:
        return f"({name}{rng.choice(['>=', '<=', '~='])}{word()})"
    if kind == 3:
        return f"({name}:1.2.840.113556.1.4.803:={rng.randint(0, 99)})"
    return f"({name}={word()})"


def tree(rng, depth):
    kind = rng.randint(0, 3)
    if depth == 0 or kind == 0:
        return leaf(rng)
    if kind == 1:
        return f"(!{tree(rng, depth - 1)})"
    inner = "".join(tree(rng, depth - 1) for _ in range(rng.randint(2, 4)))
    return f"({'&' if kind == 2 else '|'}{inner})"


def main():
    rng = random.Random(4515)
    out = []
    for words in FIXED + [tree(rng, rng.randint(0, 4)) for _ in range(200)]:
        tree_of = parse_filter(words, None, False, False, None, False)
        data = encode(compile_filter(tree_of.elements[0]))
        out.append(f"{words}\t{bytes(data).hex()}\n")
    path = pathlib.Path(__file__).parent.parent / "testdata" / "filters.txt"
    path.write_text("".join(out), encoding="utf-8")


main()
