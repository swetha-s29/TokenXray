# 🔬 TokenXray
### An Interactive Tokenization Visualizer

An interactive visual explorer that reveals how raw text is transformed into model-ready token IDs and attention masks.

🚀 **[Explore the Interactive Demo](https://tokenxray.streamlit.app/)**

---

## 📌 Overview

TokenXray is an interactive educational application designed to demonstrate how tokenization works in Natural Language Processing (NLP).

Users can enter custom text and explore the tokenization pipeline step by step, understanding how raw text is transformed into tokens, token IDs, special tokens, attention masks and model-ready inputs.

## ✨ Features

- **Interactive Text Input:** Enter custom sentences and explore tokenization results.
- **Tokenization Pipeline:** Visualize the tokenization process step by step.
- **Token Inspection:** Explore generated tokens and their corresponding token IDs.
- **Special Token Identification:** Understand the role of special tokens in model inputs.
- **Sequence Truncation:** Visualize how sequences are shortened to fit a specified length.
- **Padding Visualization:** Understand how shorter sequences are padded.
- **Attention Mask Visualization:** Explore how attention masks distinguish meaningful tokens from padding.
- **Interactive Analysis:** Analyze different text inputs and reset the results.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive user interface |
| Hugging Face Transformers | Tokenization functionality |
| BERT Tokenizer | WordPiece tokenization |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/swetha-s29/TokenXray.git
```

### 2. Navigate to the project directory

```bash
cd TokenXray
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
streamlit run advanced_app.py
```

The application will open locally in your browser.

## 🔄 Application Workflow

1. Enter custom text into the input field.
2. Submit the text for analysis.
3. Explore the tokenization pipeline.
4. Inspect generated tokens and token IDs.
5. Understand special token insertion.
6. Observe sequence truncation and padding.
7. Visualize the attention mask.
8. Explore the final model-ready representation.

## 🎯 Project Objective

To make the tokenization process easier to understand through interactive visualizations, helping learners explore how language models transform raw text into structured numerical representations.

## 🌐 Project Links

- **Interactive Demo:** [Explore TokenXray](https://tokenxray.streamlit.app/)
- **GitHub Repository:** [View Source Code](https://github.com/swetha-s29/TokenXray)

---

*TokenXray — Making the tokenization process visible, interactive and easier to understand.*
