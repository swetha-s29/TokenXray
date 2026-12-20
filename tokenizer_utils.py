from transformers import AutoTokenizer


# ============================================================
# LOAD TOKENIZER
# ============================================================

tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")


# ============================================================
# ANALYZE TEXT
# ============================================================

def analyze_text(text, max_length=10):

    # --------------------------------------------------
    # 1. NORMALIZATION
    # --------------------------------------------------

    normalized_text = tokenizer.backend_tokenizer.normalizer.normalize_str(
        text
    )


    # --------------------------------------------------
    # 2. PRE-TOKENIZATION
    # --------------------------------------------------

    pre_tokens = tokenizer.backend_tokenizer.pre_tokenizer.pre_tokenize_str(
        normalized_text
    )


    # --------------------------------------------------
    # 3. SUBWORD TOKENIZATION
    # --------------------------------------------------

    tokens = tokenizer.tokenize(normalized_text)


    # --------------------------------------------------
    # 4. VOCABULARY LOOKUP
    # --------------------------------------------------

    token_ids = tokenizer.convert_tokens_to_ids(tokens)


    # --------------------------------------------------
    # 5. SPECIAL TOKENS
    # --------------------------------------------------

    special_token_ids = tokenizer.encode(
        normalized_text,
        add_special_tokens=True
    )

    special_tokens = tokenizer.convert_ids_to_tokens(
        special_token_ids
    )


    # --------------------------------------------------
    # 6. TRUNCATION
    # --------------------------------------------------

    # First add special tokens
    # Then cut the sequence if it is longer than max_length

    truncated_output = tokenizer(
        normalized_text,
        add_special_tokens=True,
        truncation=True,
        padding=False,
        max_length=max_length
    )

    truncated_ids = truncated_output["input_ids"]

    truncated_tokens = tokenizer.convert_ids_to_tokens(
        truncated_ids
    )


    # --------------------------------------------------
    # 7. PADDING
    # --------------------------------------------------

    # Pad the truncated sequence up to max_length

    padded_output = tokenizer(
        normalized_text,
        add_special_tokens=True,
        truncation=True,
        padding="max_length",
        max_length=max_length
    )

    padded_ids = padded_output["input_ids"]

    padded_tokens = tokenizer.convert_ids_to_tokens(
        padded_ids
    )


    # --------------------------------------------------
    # 8. ATTENTION MASK
    # --------------------------------------------------

    attention_mask = padded_output["attention_mask"]


    # --------------------------------------------------
    # 9. FINAL OUTPUT
    # --------------------------------------------------

    final_output = {
        "input_ids": padded_ids,
        "attention_mask": attention_mask
    }


    # ==================================================
    # RETURN ALL RESULTS
    # ==================================================

    return {

        # Step 1
        "normalized_text": normalized_text,

        # Step 2
        "pre_tokens": pre_tokens,

        # Step 3
        "tokens": tokens,

        # Step 4
        "token_ids": token_ids,

        # Step 5
        "special_tokens": special_tokens,
        "special_token_ids": special_token_ids,

        # Step 6
        "truncated_tokens": truncated_tokens,
        "truncated_ids": truncated_ids,

        # Step 7
        "padded_tokens": padded_tokens,
        "padded_ids": padded_ids,

        # Step 8
        "attention_mask": attention_mask,

        # Step 9
        "final_output": final_output
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = analyze_text(
        "I love machine learning!",
        max_length=10
    )


    print("\n1. NORMALIZED:")
    print(result["normalized_text"])


    print("\n2. PRE-TOKENS:")
    print(result["pre_tokens"])


    print("\n3. SUBWORD TOKENS:")
    print(result["tokens"])


    print("\n4. TOKEN IDs:")
    print(result["token_ids"])


    print("\n5. SPECIAL TOKENS:")
    print(result["special_tokens"])


    print("\n5. SPECIAL TOKEN IDs:")
    print(result["special_token_ids"])


    print("\n6. TRUNCATED TOKENS:")
    print(result["truncated_tokens"])


    print("\n6. TRUNCATED IDs:")
    print(result["truncated_ids"])


    print("\n7. PADDED TOKENS:")
    print(result["padded_tokens"])


    print("\n7. PADDED IDs:")
    print(result["padded_ids"])


    print("\n8. ATTENTION MASK:")
    print(result["attention_mask"])


    print("\n9. FINAL OUTPUT:")
    print(result["final_output"])