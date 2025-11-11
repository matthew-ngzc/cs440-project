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
    base = len(WHITESPACE_ALPHABET)
    spaces_per_byte = math.ceil(math.log2(256) / math.log2(base))

    # Step 1: Encode bytes into base-|A−| whitespace sequence
    encoded_spaces = []
    for byte_value in secret_message:
        value = byte_value
        symbols_for_byte = []
        for _ in range(spaces_per_byte):
            remainder = value % base
            value //= base
            symbols_for_byte.append(WHITESPACE_ALPHABET[remainder])
        encoded_spaces.extend(symbols_for_byte)

    # Step 2: Add separator and prepare full repeating sequence
    full_encoded_stream = [SEPARATOR_WHITESPACE] + encoded_spaces
    total_encoded_spaces = len(full_encoded_stream)

    output_chars = []
    message_index = 0

    for char in cover_text:
        if char == " ":
            output_chars.append(full_encoded_stream[message_index])
            message_index += 1
            if message_index >= total_encoded_spaces:
                # Restart sequence, begin new repetition
                message_index = 0
        else:
            output_chars.append(char)

    # ✅ Append the rest of the text after the loop (if any)
    # (This ensures no truncation.)
    return "".join(output_chars)


# ---------------------------------------------------------
# EXTRACTION FUNCTION
# ---------------------------------------------------------
def extract_innamark(stego_text: str, stop_at_next_separator: bool = True) -> bytes:
    """
    Extract and reconstruct the hidden secret message from text encoded
    using embed_innamark().

    Parameters
    ----------
    stego_text : str
        The text containing hidden Unicode whitespace characters.
    stop_at_next_separator : bool, optional
        If True, extraction stops when the next φ (separator) is found.
        If False, all repetitions are concatenated.
    """

    base = len(WHITESPACE_ALPHABET)
    spaces_per_byte = math.ceil(math.log2(256) / math.log2(base))

    # Step 1 – collect encoded whitespaces (after the first φ)
    encoded_symbols = []
    found_first_separator = False

    for character in stego_text:
        # Skip everything until the first φ (separator)
        if character == SEPARATOR_WHITESPACE:
            if not found_first_separator:
                found_first_separator = True
                continue
            else:
                # Found another φ separator → stop if flag is True
                if stop_at_next_separator:
                    break
                else:
                    continue

        # Record valid symbols only *after* first separator
        if found_first_separator and character in WHITESPACE_ALPHABET:
            encoded_symbols.append(character)

    # Step 2 – convert every group of base-encoded symbols back into bytes
    recovered_bytes = bytearray()
    for i in range(0, len(encoded_symbols), spaces_per_byte):
        group = encoded_symbols[i:i + spaces_per_byte]
        if len(group) < spaces_per_byte:
            break  # incomplete block at end
        byte_value = 0
        for power, symbol in enumerate(group):
            digit_value = WHITESPACE_ALPHABET.index(symbol)
            byte_value += digit_value * (base ** power)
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