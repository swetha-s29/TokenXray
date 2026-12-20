from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")

text = "unbelievable"

# Step 1: Normalization
normalized_text = tokenizer.backend_tokenizer.normalizer.normalize_str(text)

print("RAW TEXT:")
print(text)

print("\nNORMALIZED TEXT:")
print(normalized_text)

# Step 2: Pre-tokenization

pre_tokenized = tokenizer.backend_tokenizer.pre_tokenizer.pre_tokenize_str(
    normalized_text
)

print("\nPRE-TOKENIZATION:")
print(pre_tokenized)

# Step 3: Subword tokenization

tokens = tokenizer.tokenize(text)

print("\nSUBWORD TOKENS:")
print(tokens)

# Step 4: Vocabulary lookup

token_ids = tokenizer.convert_tokens_to_ids(tokens)

print("\nVOCABULARY LOOKUP:")

for token, token_id in zip(tokens, token_ids):
    print(f"{token:15} → {token_id}")

# Step 5: Special tokens

encoded = tokenizer(
    text,
    add_special_tokens=True,
    padding=False,
    truncation=False
)

special_tokens = tokenizer.convert_ids_to_tokens(encoded["input_ids"])

print("\nSPECIAL TOKENS:")
print(special_tokens)

print("\nSPECIAL TOKEN IDs:")
print(encoded["input_ids"])

# Step 6: Truncation

max_length = 6

truncated = tokenizer(
    text,
    add_special_tokens=True,
    truncation=True,
    max_length=max_length,
    padding=False
)

print("\nTRUNCATION:")
print("Maximum length:", max_length)
print("Truncated tokens:")
print(tokenizer.convert_ids_to_tokens(truncated["input_ids"]))
print("Truncated IDs:")
print(truncated["input_ids"])

# Step 7: Padding

padded = tokenizer(
    text,
    add_special_tokens=True,
    truncation=False,
    padding="max_length",
    max_length=10
)

print("\nPADDING:")
print("Required length:", 10)

print("Padded tokens:")
print(tokenizer.convert_ids_to_tokens(padded["input_ids"]))

print("Padded IDs:")
print(padded["input_ids"])

# Step 8: Attention mask

attention_mask = padded["attention_mask"]

print("\nATTENTION MASK:")
print(attention_mask)

# Step 9: Final tokenizer output

print("\nFINAL TOKENIZER OUTPUT:")

print("input_ids:")
print(padded["input_ids"])

print("\nattention_mask:")
print(padded["attention_mask"])