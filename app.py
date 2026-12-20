import streamlit as st
from tokenizer_utils import analyze_text


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TokenXray",
    page_icon="🔬",
    layout="wide"
)


# ============================================================
# SESSION STATE
# ============================================================

if "result" not in st.session_state:
    st.session_state.result = None

if "current_step" not in st.session_state:
    st.session_state.current_step = 1

if "text_input" not in st.session_state:
    st.session_state.text_input = ""


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

/* ============================================================
   GLOBAL
   ============================================================ */

.stApp {
    background:
        linear-gradient(
            135deg,
            #2f343b 0%,
            #41474f 48%,
            #343a42 100%
        );

    color: #f5f7fa;
}


/* Professional font feel */

html,
body,
[class*="css"] {
    font-family:
        "Inter",
        "Segoe UI",
        sans-serif;
}


/* Main width */

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}


/* ============================================================
   CENTERED HEADER
   ============================================================ */

h1 {
    text-align: center !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
    color: #ffffff !important;
}

h1 + div {
    text-align: center !important;
}

.header-subtitle {
    text-align: center;
}


/* ============================================================
   CENTERED SECTION HEADINGS
   ============================================================ */

h2,
h3 {
    color: #ffffff !important;
}


/* Tokenization Journey */

.journey-heading {
    text-align: center;
}


/* ============================================================
   BUTTONS
   ============================================================ */

div.stButton > button {
    border-radius: 9px;
    border: 1px solid rgba(56, 189, 248, 0.42);

    background:
        linear-gradient(
            135deg,
            rgba(14, 165, 233, 0.15),
            rgba(56, 189, 248, 0.08)
        );

    color: #e0f2fe;
    font-weight: 600;
    min-height: 38px;

    transition:
        all 0.2s ease;
}


div.stButton > button:hover {
    border-color: #38bdf8;

    background:
        linear-gradient(
            135deg,
            rgba(14, 165, 233, 0.28),
            rgba(56, 189, 248, 0.15)
        );

    color: #ffffff;
}


/* ============================================================
   INPUT
   ============================================================ */

textarea {
    border-radius: 12px !important;
}


/* ============================================================
   FLOWCHART STEP CARD
   ============================================================ */

.step-number {
    color: #38bdf8;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1px;
}

.step-title {
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
}

.step-description {
    color: #aeb8c4;
    font-size: 11px;
    line-height: 1.35;
}


/* ============================================================
   SELECTED STEP
   ============================================================ */

.selected-step {
    border-left: 3px solid #38bdf8;
    padding-left: 10px;
    background: rgba(56, 189, 248, 0.07);
    border-radius: 6px;
}


/* ============================================================
   ARROW
   ============================================================ */

.flow-arrow {
    text-align: center;
    color: #38bdf8;
    font-size: 18px;
    line-height: 18px;
}


/* ============================================================
   DETAIL AREA
   ============================================================ */

.detail-title {
    color: #38bdf8;
    font-size: 26px;
    font-weight: 800;
}

.detail-description {
    color: #cbd5e1;
    font-size: 14px;
}


/* ============================================================
   OUTPUT
   ============================================================ */

.output-title {
    color: #ffffff;
    font-size: 17px;
    font-weight: 700;
}

.why-title {
    color: #ffffff;
    font-size: 17px;
    font-weight: 700;
}


/* ============================================================
   DIVIDER
   ============================================================ */

hr {
    border-color: rgba(255, 255, 255, 0.10);
}


/* ============================================================
   PROGRESS
   ============================================================ */

.stProgress > div > div > div {
    background-color: #38bdf8;
}

</style>
""",
    unsafe_allow_html=True
)


# ============================================================
# HEADER
# ============================================================

st.title("🔬 TokenXray")

st.markdown(
    """
    <div class="header-subtitle">
        Visualize how raw text becomes model-ready tokens
    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# INPUT SECTION
# ============================================================

st.markdown("### 📝 Input Text")

st.caption("Try an example:")


# ============================================================
# EXAMPLE BUTTONS
# ============================================================

example_col1, example_col2, example_col3 = st.columns(3)


with example_col1:

    if st.button(
        "I love machine learning!",
        key="example_1",
        use_container_width=True
    ):

        st.session_state.text_input = (
            "I love machine learning!"
        )

        st.rerun()


with example_col2:

    if st.button(
        "Tokenization is important.",
        key="example_2",
        use_container_width=True
    ):

        st.session_state.text_input = (
            "Tokenization is important."
        )

        st.rerun()


with example_col3:

    if st.button(
        "Understanding AI takes practice.",
        key="example_3",
        use_container_width=True
    ):

        st.session_state.text_input = (
            "Understanding AI takes practice."
        )

        st.rerun()


# ============================================================
# TEXT INPUT
# ============================================================

text_input = st.text_area(
    "Enter your text",
    key="text_input",
    placeholder="Type your own sentence here...",
    height=120,
    label_visibility="collapsed"
)


# ============================================================
# CONTROLS
# ============================================================

control_col1, control_col2, control_col3 = st.columns(
    [2, 1, 1]
)


with control_col1:

    max_length = st.slider(
        "Maximum Sequence Length",
        min_value=5,
        max_value=50,
        value=10,
        step=1
    )


with control_col2:

    analyze_clicked = st.button(
        "🔍 Analyze Text",
        use_container_width=True
    )


with control_col3:

    reset_clicked = st.button(
        "↻ Reset",
        use_container_width=True
    )


# ============================================================
# RESET
# ============================================================

if reset_clicked:

    st.session_state.result = None
    st.session_state.current_step = 1
    st.session_state.text_input = ""

    st.rerun()


# ============================================================
# ANALYZE
# ============================================================

if analyze_clicked:

    if text_input.strip() == "":

        st.warning(
            "Please enter some text first."
        )

    else:

        with st.spinner("Analyzing text..."):

            result = analyze_text(
                text_input,
                max_length=max_length
            )

        st.session_state.result = result
        st.session_state.current_step = 1


# ============================================================
# STEP INFORMATION
# ============================================================

steps = [
    (
        "01",
        "Normalization",
        "Clean and standardize the text"
    ),

    (
        "02",
        "Pre-tokenization",
        "Split text into basic pieces"
    ),

    (
        "03",
        "Subword Tokenization",
        "Break words into subwords"
    ),

    (
        "04",
        "Vocabulary Lookup",
        "Convert tokens into IDs"
    ),

    (
        "05",
        "Special Tokens",
        "Add model control tokens"
    ),

    (
        "06",
        "Truncation",
        "Cut the sequence if too long"
    ),

    (
        "07",
        "Padding",
        "Make the sequence fixed length"
    ),

    (
        "08",
        "Attention Mask",
        "Tell the model what to attend to"
    ),

    (
        "09",
        "Final Output",
        "Prepare the model-ready input"
    )
]


# ============================================================
# TOKENIZATION JOURNEY
# ============================================================

st.divider()

journey_title = st.columns([1, 2, 1])

with journey_title[1]:

    st.markdown(
        "<div class='journey-heading'>"
        "<h2>🧩 Tokenization Journey</h2>"
        "</div>",
        unsafe_allow_html=True
    )


# ============================================================
# MAIN TWO-COLUMN AREA
#
# LEFT  = COMPACT FLOWCHART
# RIGHT = LARGE OUTPUT
# ============================================================

flow_col, detail_col = st.columns(
    [0.78, 2.22],
    gap="large"
)


# ============================================================
# LEFT — VISUAL FLOWCHART
# ============================================================

with flow_col:

    st.markdown("#### Pipeline")

    for i, (number, title, description) in enumerate(steps):

        step_index = i + 1


        # ----------------------------------------------------
        # STEP CARD
        # ----------------------------------------------------

        if st.session_state.current_step == step_index:

            step_container = st.container(
                border=True
            )

            with step_container:

                st.markdown(
                    f"🔵 **{number} — {title}**"
                )

                st.caption(
                    description
                )

        else:

            step_container = st.container(
                border=True
            )

            with step_container:

                st.markdown(
                    f"**{number} — {title}**"
                )

                st.caption(
                    description
                )


        # ----------------------------------------------------
        # OPEN BUTTON
        # ----------------------------------------------------

        if st.button(
            f"Open {number}",
            key=f"open_step_{step_index}",
            use_container_width=True
        ):

            st.session_state.current_step = step_index

            st.rerun()


        # ----------------------------------------------------
        # CONNECTING ARROW
        # ----------------------------------------------------

        if step_index < 9:

            st.markdown(
                """
                <div class="flow-arrow">
                    ↓
                </div>
                """,
                unsafe_allow_html=True
            )


# ============================================================
# RIGHT — DETAIL / OUTPUT
# ============================================================

with detail_col:

    current_step = st.session_state.current_step

    number, title, description = steps[
        current_step - 1
    ]


    # ========================================================
    # STEP HEADER
    # ========================================================

    st.markdown(
        f"<div class='detail-title'>"
        f"{number} — {title}"
        f"</div>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"<div class='detail-description'>"
        f"{description}"
        f"</div>",
        unsafe_allow_html=True
    )

    st.divider()


    # ========================================================
    # NO RESULT
    # ========================================================

    if st.session_state.result is None:

        st.info(
            "Enter some text above and click "
            "**Analyze Text**. Then select any step "
            "from the pipeline."
        )


    # ========================================================
    # RESULT AVAILABLE
    # ========================================================

    else:

        result = st.session_state.result


        # ====================================================
        # 01 — NORMALIZATION
        # ====================================================

        if current_step == 1:

            st.markdown(
                "### Output"
            )

            st.code(
                result["normalized_text"],
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "The tokenizer normalizes the input before "
                "breaking it into tokens."
            )


        # ====================================================
        # 02 — PRE-TOKENIZATION
        # ====================================================

        elif current_step == 2:

            st.markdown(
                "### Output"
            )

            st.code(
                str(result["pre_tokens"]),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "Pre-tokenization identifies basic pieces "
                "such as words and punctuation."
            )


        # ====================================================
        # 03 — SUBWORD TOKENIZATION
        # ====================================================

        elif current_step == 3:

            st.markdown(
                "### Output"
            )

            st.code(
                str(result["tokens"]),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "Words can be broken into smaller subword "
                "pieces using the tokenizer vocabulary."
            )


        # ====================================================
        # 04 — VOCABULARY LOOKUP
        # ====================================================

        elif current_step == 4:

            st.markdown(
                "### Token → Vocabulary ID"
            )

            for token, token_id in zip(
                result["tokens"],
                result["token_ids"]
            ):

                token_col, id_col = st.columns(
                    [2, 1]
                )

                with token_col:

                    st.code(
                        str(token),
                        language="text"
                    )

                with id_col:

                    st.code(
                        str(token_id),
                        language="text"
                    )


            st.markdown(
                "### Why?"
            )

            st.write(
                "Each token is converted into an integer ID "
                "representing its position in the vocabulary."
            )


        # ====================================================
        # 05 — SPECIAL TOKENS
        # ====================================================

        elif current_step == 5:

            st.markdown(
                "### Special Tokens"
            )

            st.code(
                str(result["special_tokens"]),
                language="text"
            )

            st.markdown(
                "### Special Token IDs"
            )

            st.code(
                str(result["special_token_ids"]),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "Special tokens provide structural information "
                "required by the BERT model."
            )


        # ====================================================
        # 06 — TRUNCATION
        # ====================================================

        elif current_step == 6:

            st.markdown(
                "### After Truncation"
            )

            st.code(
                str(result["truncated_tokens"]),
                language="text"
            )

            st.markdown(
                "### Truncated IDs"
            )

            st.code(
                str(result["truncated_ids"]),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                f"If the sequence is longer than the selected "
                f"maximum length ({max_length}), extra tokens "
                "are removed."
            )


        # ====================================================
        # 07 — PADDING
        # ====================================================

        elif current_step == 7:

            st.markdown(
                "### After Padding"
            )

            st.code(
                str(result["padded_tokens"]),
                language="text"
            )

            st.markdown(
                "### Padded IDs"
            )

            st.code(
                str(result["padded_ids"]),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                f"Padding makes the sequence exactly "
                f"{max_length} positions long."
            )


        # ====================================================
        # 08 — ATTENTION MASK
        # ====================================================

        elif current_step == 8:

            st.markdown(
                "### Attention Mask"
            )

            st.code(
                str(result["attention_mask"]),
                language="text"
            )

            st.markdown(
                "### Meaning"
            )

            st.write(
                "**1** = real token"
            )

            st.write(
                "**0** = padding"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "The attention mask tells the model which "
                "positions contain meaningful tokens and "
                "which positions are padding."
            )


        # ====================================================
        # 09 — FINAL OUTPUT
        # ====================================================

        elif current_step == 9:

            st.markdown(
                "### Final Input IDs"
            )

            st.code(
                str(
                    result["final_output"]["input_ids"]
                ),
                language="text"
            )

            st.markdown(
                "### Final Attention Mask"
            )

            st.code(
                str(
                    result["final_output"]["attention_mask"]
                ),
                language="text"
            )

            st.markdown(
                "### Why?"
            )

            st.write(
                "This is the final model-ready representation. "
                "The token IDs and attention mask can now be "
                "passed to the model."
            )


# ============================================================
# PROGRESS
# ============================================================

if st.session_state.result is not None:

    st.divider()

    current_step = st.session_state.current_step

    st.progress(
        current_step / 9
    )

    st.caption(
        f"Exploring Step {current_step} of 9"
    )