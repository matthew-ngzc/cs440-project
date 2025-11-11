import math

# ---------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------
SEPARATOR_WHITESPACE = "\u2004"  # φ separator (three-per-em space)
WHITESPACE_ALPHABET = [
    "\u2008",  # punctuation space  → base-4 digit 0
    "\u2009",  # thin space         → base-4 digit 1
    "\u202F"#,  # narrow no-break    → base-4 digit 2
    #"\u205F",  # medium math space  → base-4 digit 3
]


# ---------------------------------------------------------
# EMBEDDING FUNCTION
# ---------------------------------------------------------
def embed_innamark(cover_text: str, secret_message: bytes) -> str:
    """
    Embed a secret message into a cover text by replacing ASCII spaces
    with Unicode whitespace characters according to the Innamark algorithm.
    """

    base = len(WHITESPACE_ALPHABET)
    spaces_per_byte = math.ceil(math.log2(256) / math.log2(base))  # should be 4 for base-4

    # Step 1: Convert bytes to Unicode spaces
    encoded_spaces = []
    for byte_value in secret_message:
        temp_value = byte_value
        symbols_for_byte = []
        for _ in range(spaces_per_byte):
            symbols_for_byte.append(WHITESPACE_ALPHABET[temp_value % base])
            temp_value //= base
        # Append least-significant-first (reverse for decoding)
        encoded_spaces.extend(symbols_for_byte)

    # Insert φ separator at the start
    encoded_spaces.insert(0, SEPARATOR_WHITESPACE)

    # Step 2: Replace spaces in the cover text one-for-one
    output_chars = []
    encoded_index = 0

    for char in cover_text:
        if char == " ":
            if encoded_index < len(encoded_spaces):
                output_chars.append(encoded_spaces[encoded_index])
                encoded_index += 1
            else:
                output_chars.append(" ")
        else:
            output_chars.append(char)

    return "".join(output_chars)


# ---------------------------------------------------------
# EXTRACTION FUNCTION
# ---------------------------------------------------------
def extract_innamark(stego_text: str) -> bytes:
    """
    Extract a hidden secret message from stego text produced by embed_innamark().
    """

    base = len(WHITESPACE_ALPHABET)
    spaces_per_byte = math.ceil(math.log2(256) / math.log2(base))

    # Step 1: Collect all whitespace symbols after separator
    encoded_symbols = []
    separator_found = False

    for char in stego_text:
        if char == SEPARATOR_WHITESPACE and not separator_found:
            separator_found = True
            continue
        if char in WHITESPACE_ALPHABET and separator_found:
            encoded_symbols.append(char)

    # Step 2: Decode every 4 symbols → 1 byte
    recovered_bytes = bytearray()
    for i in range(0, len(encoded_symbols), spaces_per_byte):
        group = encoded_symbols[i:i + spaces_per_byte]
        if len(group) < spaces_per_byte:
            break
        byte_value = 0
        for power, symbol in enumerate(group):
            digit = WHITESPACE_ALPHABET.index(symbol)
            byte_value += digit * (base ** power)
        recovered_bytes.append(byte_value)

    return bytes(recovered_bytes)


# ---------------------------------------------------------
# VISUALIZATION FUNCTION
# ---------------------------------------------------------
def visualize_whitespaces(text: str) -> str:
    """Show invisible Unicode spaces as \\uXXXX codes."""
    return "".join(
        f"[\\u{ord(ch):04X}]" if ch.isspace() and ch != " " else ch for ch in text
    )

# ---------------------------------------------------------
# FILE SAVER
# ---------------------------------------------------------
def save_to_file(filename: str, content: str):
    """Save a given string into a .txt file (UTF-8)."""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Saved: {filename}")

# ---------------------------------------------------------
# EXAMPLE USAGE
# ---------------------------------------------------------
if __name__ == "__main__":
    cover = """Trains are really unpredictable. Even in the middle of a forest two rails can appear out of nowhere, and a 1.5-mile fully loaded coal drag, heading east out of the low-sulfur mines of the PRB, will be right on your ass the next moment.
I was doing laundry in my basement, and I tripped over a metal bar that wasn't there the moment before. I looked down: "Rail? WTF?" and then I saw concrete sleepers underneath and heard the rumbling. Deafening railroad horn. I dumped my wife's pants, unfolded, and dove behind the water heater. It was a double-stacked Z train, headed east towards the fast single track of the BNSF Emporia Sub (Flint Hills). Majestic as hell: 75 mph, 6 units, distributed power: 4 ES44DC's pulling, and 2 Dash-9's pushing, all in run 8. Whole house smelled like diesel for a couple of hours! Fact is, there is no way to discern which path a train will take, so you really have to be watchful. If only there were some way of knowing the routes trains travel; maybe some sort of marks on the ground, like twin iron bars running along the paths trains take. You could look for trains when you encounter the iron bars on the ground, and avoid these sorts of collisions. But such a measure would be extremely expensive. And how would one enforce a rule keeping the trains on those paths? A big hole in homeland security is railway engineer screening and hijacking prevention. There is nothing to stop a rogue engineer, or an ISIS terrorist, from driving a train into the Pentagon, the White House or the Statue of Liberty, and our government has done fuck-all to prevent it."""

    secret = b"MATTHEWW"

    stego_text = embed_innamark(cover, secret)
    visualized = visualize_whitespaces(stego_text)
    recovered_bytes = extract_innamark(stego_text)

    print("🔹 Original cover text:")
    print(cover)
    print("\n🔹 Stego text (hidden message embedded):")
    print(stego_text)
    print("\n🔹 Stego text visualized (Unicode spaces shown):")
    print(visualized)
    print("\n🔹 Extracted secret message (raw bytes):", list(recovered_bytes))
    print("🔹 Extracted secret message (decoded):", recovered_bytes.decode("utf-8"))

    # Save outputs
    save_to_file("cover_text.txt", cover)
    save_to_file("stego_text.txt", stego_text)
    save_to_file("stego_visualized.txt", visualized)