"""Generate fake customer files in samples/ (all data is invented).

CPFs are created by the check-digit algorithm from random numbers, so they
belong to nobody. Some rows get intentional problems to exercise the cleaner.

Run: python scripts/generate_samples.py
"""

import csv
import random
from pathlib import Path

import pandas as pd

from csv_cleaner.validators import cpf_check_digit

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
HEADER = ["Name", "CPF", "Email", "Phone", "CEP", "Birth Date", "Credit Limit", "City"]

FIRST_NAMES = [
    "Ana",
    "Bruno",
    "Carla",
    "Diego",
    "Eduarda",
    "Felipe",
    "Gabriela",
    "Henrique",
    "Isabela",
    "João",
    "Larissa",
    "Marcos",
    "Natália",
    "Otávio",
    "Paula",
    "Rafael",
    "Sabrina",
    "Thiago",
    "Vanessa",
    "Wagner",
    "Júlia",
    "Caio",
    "Letícia",
    "André",
]
LAST_NAMES = [
    "Silva",
    "Souza",
    "Oliveira",
    "Santos",
    "Lima",
    "Pereira",
    "Costa",
    "Almeida",
    "Ferreira",
    "Rodrigues",
    "Gomes",
    "Martins",
    "Araújo",
    "Ribeiro",
    "da Rocha",
]
CITIES = ["São Paulo", "Campinas", "Santos", "Guarulhos", "Osasco", "Sorocaba"]
DOMAINS = ["example.com", "mail.test", "example.org"]


def fake_cpf(rng: random.Random, formatted: bool = True) -> str:
    base = "".join(str(rng.randint(0, 9)) for _ in range(9))
    first = cpf_check_digit(base)
    digits = base + str(first) + str(cpf_check_digit(base + str(first)))
    if formatted:
        return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"
    return digits


def broken_cpf(rng: random.Random) -> str:
    """A CPF whose last digit is wrong on purpose."""
    cpf = fake_cpf(rng)
    wrong = (int(cpf[-1]) + 1) % 10
    return cpf[:-1] + str(wrong)


def good_row(rng: random.Random, index: int) -> list[str]:
    first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
    user = f"{first}.{last}".lower().replace(" ", "")
    user = user.translate(str.maketrans("áãâéêíóôõúç", "aaaeeiooouc"))
    phone = f"(11) 9{rng.randint(1000, 9999)}-{rng.randint(1000, 9999)}"
    cep = f"{rng.randint(1000, 19999):05d}-{rng.randint(0, 999):03d}"
    birth = f"{rng.randint(1, 28):02d}/{rng.randint(1, 12):02d}/{rng.randint(1960, 2004)}"
    limit = f"{rng.randint(1, 9)}.{rng.randint(0, 999):03d},{rng.randint(0, 99):02d}"
    return [
        f"{first} {last}",
        fake_cpf(rng),
        f"{user}{index}@{rng.choice(DOMAINS)}",
        phone,
        cep,
        birth,
        limit,
        rng.choice(CITIES),
    ]


def build_rows() -> list[list[str]]:
    rng = random.Random(42)  # fixed seed -> same file every time
    rows = [good_row(rng, i) for i in range(1, 47)]

    # Formatting problems the cleaner should FIX (these rows stay valid):
    rows[1][0] = "  MARIA DA   CONCEIÇÃO  "
    rows[3][0] = "pedro henrique dos santos"
    rows[5][3] = "+55 11 98888-7777"
    rows[7][5] = "1985-07-14"
    rows[9][6] = "R$ 12.500,00"
    rows[11][4] = "04567890"
    rows[13][1] = rows[13][1].replace(".", "").replace("-", "")
    rows[15][2] = rows[15][2].upper()

    # Problems the validators should REJECT:
    problems = [
        [
            "Lucas Mendes",
            broken_cpf(rng),
            "lucas.mendes@example.com",
            "(11) 91234-5678",
            "01310-100",
            "10/03/1990",
            "2.000,00",
            "São Paulo",
        ],
        [
            "Fernanda Alves",
            "111.111.111-11",
            "fernanda@example.com",
            "(11) 92345-6789",
            "01311-000",
            "22/08/1988",
            "1.500,00",
            "Santos",
        ],
        [
            "Ricardo Nunes",
            fake_cpf(rng),
            "ricardo.nunes@",
            "(11) 93456-7890",
            "02020-020",
            "05/05/1979",
            "3.000,00",
            "Campinas",
        ],
        [
            "Beatriz Moura",
            fake_cpf(rng),
            "",
            "(11) 94567-8901",
            "03030-030",
            "12/12/1995",
            "800,00",
            "Osasco",
        ],
        [
            "Gustavo Reis",
            fake_cpf(rng),
            "gustavo.reis@example.com",
            "(11) 95678-9012",
            "1234-56",
            "01/01/1992",
            "1.200,00",
            "Guarulhos",
        ],
        [
            "Camila Duarte",
            fake_cpf(rng),
            "camila.duarte@example.com",
            "(11) 96789-0123",
            "04040-040",
            "15/06/2099",
            "2.200,00",
            "Sorocaba",
        ],
        [
            "Rodrigo Prado",
            fake_cpf(rng),
            "rodrigo.prado@example.com",
            "(11) 97890-1234",
            "05050-050",
            "31/02/1990",
            "900,00",
            "São Paulo",
        ],
        [
            "Patrícia Lopes",
            fake_cpf(rng),
            "patricia.lopes@example.com",
            "1234",
            "06060-060",
            "20/04/1987",
            "abc",
            "Santos",
        ],
        [
            "",
            fake_cpf(rng),
            "sem.nome@example.com",
            "(11) 98901-2345",
            "07070-070",
            "09/09/1999",
            "1.000,00",
            "Campinas",
        ],
        # Same CPF as row 3 of the file (written without punctuation):
        [
            "Mariana Teixeira",
            rows[1][1].replace(".", "").replace("-", ""),
            "mariana.teixeira@example.com",
            "(11) 99012-3456",
            "08080-080",
            "03/03/1993",
            "1.100,00",
            "Osasco",
        ],
        # Same e-mail as row 2, different case:
        [
            "Leonardo Castro",
            fake_cpf(rng),
            rows[0][2].upper(),
            "(11) 90123-4567",
            "09090-090",
            "11/11/1991",
            "1.300,00",
            "Guarulhos",
        ],
        # Two problems in one row:
        [
            "Simone Barros",
            broken_cpf(rng),
            "simone at example.com",
            "(11) 91111-2222",
            "10101-010",
            "07/07/1977",
            "600,00",
            "Sorocaba",
        ],
    ]
    rows += problems
    rows.insert(20, [""] * len(HEADER))
    rows.insert(40, ["   "] + [""] * (len(HEADER) - 1))
    return rows


def main() -> None:
    SAMPLES.mkdir(exist_ok=True)
    rows = build_rows()

    # Like a Brazilian Excel export: ';' separator and latin-1 encoding.
    with open(SAMPLES / "customers.csv", "w", encoding="latin-1", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(HEADER)
        writer.writerows(rows)

    pd.DataFrame(rows, columns=HEADER).to_excel(SAMPLES / "customers.xlsx", index=False)
    print(f"Wrote {len(rows)} rows to {SAMPLES}")


if __name__ == "__main__":
    main()
