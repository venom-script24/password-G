import secrets
import string

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class Fore:
        RED = GREEN = YELLOW = CYAN = MAGENTA = WHITE = ""

    class Style:
        BRIGHT = DIM = RESET_ALL = ""


# ================= CONFIGURATION =================

SPECIALS = "@#$!&*_+-"

TITLE = Fore.CYAN
INFO = Fore.WHITE
SUCCESS = Fore.GREEN
WARNING = Fore.YELLOW
ERROR = Fore.RED
ACCENT = Fore.MAGENTA

ALPHABET = string.ascii_letters + string.digits


# ================= WORD STYLING =================

def style_word(word, use_leet=True):

    clean = "".join(c for c in word if c.isalnum())

    if not clean:
        return ""

    chars = list(clean.capitalize())

    leet = {
        "a": "@",
        "e": "3",
        "i": "1",
        "o": "0",
        "s": "$"
    }

    if use_leet and len(chars) > 3:

        positions = [
            i for i in range(1, len(chars))
            if chars[i].lower() in leet
        ]

        if positions:
            i = secrets.choice(positions)
            chars[i] = leet[chars[i].lower()]

    return "".join(chars)


# ================= DATE PARSER =================

def parse_dob(value):

    digits = "".join(
        c for c in value if c.isdigit()
    )

    if len(digits) == 8:
        return digits[4:], digits[:4]

    if len(digits) == 6:
        return digits[4:], digits[:4]

    if len(digits) == 4:
        return digits, digits[-2:]

    return "", ""


# ================= PASSWORD GENERATOR =================

def generate_passwords(
    data,
    length,
    specials,
    count=5,
    special_count=4
):

    if length < 1:
        raise ValueError("Password length must be positive.")

    if not 0 <= special_count <= length:
        raise ValueError("Invalid special character count.")

    if special_count > 0 and not specials:
        raise ValueError("No valid special characters.")

    # Personal information
    name_parts = data["name"].split()

    first = style_word(name_parts[0], False) if name_parts else ""
    initials = "".join(p[0].upper() for p in name_parts if p)

    pet = style_word(data["pet"])
    city = style_word(data["city"], False)
    hobby = style_word(data["hobby"])

    email_prefix = data["email"].split("@")[0]
    email_word = style_word(email_prefix, False)

    phone = "".join(
        c for c in data["phone"] if c.isdigit()
    )

    phone_pair = phone[-2:] if len(phone) >= 2 else ""

    year, day_month = parse_dob(data["dob"])

    personal_digits = (
        phone_pair or year[-2:] or day_month[:2]
    )

    # Memorable combinations
    patterns = [
        [first, pet, city, hobby],
        [pet, first, hobby, city],
        [first, city, hobby],
        [pet, city, first],
        [initials, hobby, pet],
        [city, email_word, pet],
        [hobby, first, pet],
        [first, hobby, city]
    ]

    patterns = [
        [word for word in pattern if word]
        for pattern in patterns
    ]

    patterns = [
        pattern for pattern in patterns if pattern
    ]

    passwords = set()
    attempts = 0

    while len(passwords) < count and attempts < 10000:

        attempts += 1

        # Available space for memorable words
        word_capacity = length - special_count

        parts = []

        if patterns:

            pattern = patterns[
                (attempts - 1) % len(patterns)
            ]

            used_length = 0

            # Keep recognizable words when they fit
            for word in pattern:

                if used_length + len(word) <= word_capacity:

                    parts.append(word)
                    used_length += len(word)

            # Add personal number when space permits
            if (
                personal_digits
                and used_length + len(personal_digits) <= word_capacity
            ):
                parts.append(personal_digits)

        # Generate exactly the requested special characters
        special_chars = [
            secrets.choice(specials)
            for _ in range(special_count)
        ]

        # Put special characters between memorable words
        password_parts = []

        for i, word in enumerate(parts):

            password_parts.append(word)

            if i < len(parts) - 1 and i < special_count:
                password_parts.append(special_chars[i])

        used_specials = min(
            max(len(parts) - 1, 0),
            special_count
        )

        # Add remaining special characters
        remaining_specials = special_chars[used_specials:]

        password_parts.extend(remaining_specials)

        memorable_base = "".join(password_parts)

        # Independent random characters
        # These are not taken from personal details
        remaining_length = length - len(memorable_base)

        random_padding = "".join(
            secrets.choice(ALPHABET)
            for _ in range(remaining_length)
        )

        password = memorable_base + random_padding

        # Verify exact requirements
        if (
            len(password) == length
            and sum(c in specials for c in password) == special_count
        ):
            passwords.add(password)

    if len(passwords) < count:
        raise ValueError(
            "Unable to generate unique passwords. "
            "Try increasing the password length."
        )

    return list(passwords)


# ================= PASSWORD ANALYSIS =================

def analyze(password, specials):

    special_total = sum(
        c in specials for c in password
    )

    # This is a length-based indicator, not actual entropy.
    # Personal information makes actual guessing resistance lower.

    if len(password) >= 24 and special_total >= 4:
        strength = "VERY STRONG"
        color = SUCCESS

    elif len(password) >= 16:
        strength = "STRONG"
        color = SUCCESS

    elif len(password) >= 10:
        strength = "MODERATE"
        color = WARNING

    else:
        strength = "WEAK"
        color = ERROR

    return strength, color


# ================= MAIN PROGRAM =================

def main():

    print(TITLE + Style.DIM)
    print("=" * 65)
    print("          MEMORABLE PERSONAL PASSWORD GENERATOR")
    print("=" * 65)

    # Personal details

    print(WARNING + "\n[ PERSONAL DETAILS ]\n")

    data = {
        "name": input("Full Name: ").strip(),
        "dob": input("Date of Birth (DD/MM/YYYY): ").strip(),
        "phone": input("Phone Number: ").strip(),
        "email": input("Email Address: ").strip(),
        "pet": input("Pet Name: ").strip(),
        "city": input("City / Address: ").strip(),
        "hobby": input("Favorite Word / Hobby: ").strip()
    }

    # Password settings

    print(WARNING + "\n[ PASSWORD SETTINGS ]\n")

    length_input = input(
        "Password length (default 24): "
    ).strip()

    try:
        length = int(length_input) if length_input else 24
    except ValueError:
        print(ERROR + "Invalid password length.")
        return

    if not 1 <= length <= 10000:
        print(ERROR + "Choose a length between 1 and 10000.")
        return

    special_input = input(
        "Special characters (default @#$!&*_+-): "
    ).strip()

    specials = "".join(dict.fromkeys(
        c for c in (special_input or SPECIALS)
        if c in SPECIALS
    ))

    special_count_input = input(
        "Special characters per password (default 4): "
    ).strip()

    try:
        special_count = (
            int(special_count_input)
            if special_count_input else 4
        )
    except ValueError:
        print(ERROR + "Invalid special character count.")
        return

    if not 0 <= special_count <= length:
        print(ERROR + "Special character count cannot exceed password length.")
        return

    count_input = input(
        "Number of passwords (default 5): "
    ).strip()

    try:
        count = int(count_input) if count_input else 5
    except ValueError:
        print(ERROR + "Invalid password count.")
        return

    if not 1 <= count <= 20:
        print(ERROR + "Choose between 1 and 20.")
        return

    # Generate passwords

    try:

        passwords = generate_passwords(
            data,
            length,
            specials,
            count,
            special_count
        )

    except ValueError as error:

        print(ERROR + str(error))
        return

    results = []

    # Display results

    print(TITLE + "\n[ GENERATED PASSWORDS ]")
    print("-" * 65)

    for i, password in enumerate(passwords, 1):

        strength, color = analyze(
            password,
            specials
        )

        actual_specials = sum(
            c in specials for c in password
        )

        results.append({
            "password": password,
            "strength": strength,
            "color": color
        })

        print(TITLE + f"\nPASSWORD {i}")

        print(INFO + password)

        print(INFO + f"Length: {len(password)}")

        print(
            INFO +
            f"Special characters: {actual_specials}/{special_count}"
        )

        print(
            INFO +
            f"Numbers: {sum(c.isdigit() for c in password)}"
        )

        print(
            INFO +
            f"Uppercase: {sum(c.isupper() for c in password)}"
        )

        print(
            INFO +
            f"Lowercase: {sum(c.islower() for c in password)}"
        )

        print(color + f"Strength indicator: {strength}")

    # Recommendation

    print(SUCCESS + Style.DIM)
    print("\n" + "=" * 65)
    print("                  MY RECOMMENDATION")
    print("=" * 65)

    best = results[0]

    print(INFO + best["password"])

    print(
        best["color"] +
        f"Strength indicator: {best['strength']}"
    )

    print(SUCCESS + f"Length: {len(best['password'])}")

    print(
        SUCCESS +
        f"Special characters: {special_count}"
    )

    # Ranking

    print(ACCENT + "\n[ PASSWORD RANKING ]")

    for rank, item in enumerate(results, 1):

        print(
            INFO +
            f"{rank}. {item['strength']} | {item['password']}"
        )

    # Security recommendations

    print(WARNING + "\n[ SECURITY RECOMMENDATIONS ]")

    print(INFO + "1. Avoid using personal details in real passwords.")
    print(INFO + "2. Never reuse passwords.")
    print(INFO + "3. Enable two-factor authentication.")
    print(INFO + "4. Use a trusted password manager.")
    print(INFO + "5. Prefer fully random passwords for important accounts.")
    print(INFO + "6. Never share generated passwords.")
    print(INFO + "7. No password is guaranteed unbreakable.")

    print(SUCCESS + "\nGENERATION COMPLETED!")


# ================= PROGRAM ENTRY =================

if __name__ == "__main__":
    main()