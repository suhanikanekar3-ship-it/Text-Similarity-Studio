
import streamlit as st
import pandas as pd
import plotly.express as px
import string
from pypdf import PdfReader
import io

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Text Similarity Studio",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "📄 Document Comparison", "📈 Analysis", "📜 Comparison History"]
)

st.sidebar.divider()

st.sidebar.info(
    "A Python-based text similarity analysis project."
)


# Similarity threshold setting

similarity_threshold = st.sidebar.slider(
    "High Similarity Warning (%)",
    min_value=10,
    max_value=100,
    value=50,
    step=5
)


# --------------------------------
# TEXT CLEANING FUNCTION
# --------------------------------

def clean_text(text):

    text = text.lower()

    for character in string.punctuation:
        text = text.replace(character, "")

    words = text.split()

    return words


# --------------------------------
# READ TEXT AND PDF FILES
# --------------------------------

def extract_file_text(uploaded_file):

    if uploaded_file is None:
        return ""

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".txt"):

        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="replace"
        )

    elif file_name.endswith(".pdf"):

        pdf = PdfReader(uploaded_file)

        extracted_text = ""

        for page in pdf.pages:
            extracted_text += page.extract_text() or ""
            extracted_text += "\n"

        return extracted_text

    return ""


# --------------------------------
# UPLOAD FILE CALLBACKS
# --------------------------------

def load_document1():
    uploaded_file = st.session_state.file1_upload

    if uploaded_file is not None:
        extracted = extract_file_text(uploaded_file)
        st.session_state.document1_saved = extracted
        st.session_state.document1_input = extracted


def load_document2():
    uploaded_file = st.session_state.file2_upload

    if uploaded_file is not None:
        extracted = extract_file_text(uploaded_file)
        st.session_state.document2_saved = extracted
        st.session_state.document2_input = extracted


# --------------------------------
# SIMILARITY CALCULATION
# --------------------------------

def calculate_similarity(words1, words2):

    set1 = set(words1)
    set2 = set(words2)

    common_words = set1.intersection(set2)
    total_words = set1.union(set2)

    if len(total_words) == 0:
        return 0

    similarity = (len(common_words) / len(total_words)) * 100

    return similarity


# --------------------------------
# SAVE DOCUMENTS BETWEEN PAGES
# --------------------------------

def save_document1():
    st.session_state.document1_saved = st.session_state.document1_input


def save_document2():
    st.session_state.document2_saved = st.session_state.document2_input


if "document1_saved" not in st.session_state:
    st.session_state.document1_saved = ""

if "comparison_history" not in st.session_state:
    st.session_state.comparison_history = []

if "document2_saved" not in st.session_state:
    st.session_state.document2_saved = ""



# --------------------------------
# BUILT-IN SAMPLE DOCUMENTS
# --------------------------------

sample_document1 = """
Python is a powerful programming language.
It is easy to learn and useful for data science.
Python supports machine learning and data analysis.
"""

sample_document2 = """
Python is a popular programming language.
It is useful for beginners and data science.
Python supports data analysis and automation.
"""

sample_document3 = """
Machine learning is a branch of artificial intelligence.
It uses data to train computer systems.
Python is commonly used for machine learning.
"""


# --------------------------------
# GENERATE PDF REPORT
# --------------------------------


def generate_pdf_report():

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=50,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.units import mm
    from datetime import datetime
    from xml.sax.saxutils import escape

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=21,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=15,
        spaceAfter=9
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=7
    )

    content = []

    similarity = st.session_state.last_similarity

    # Title

    content.append(
        Paragraph(
            "TEXT SIMILARITY STUDIO",
            title_style
        )
    )

    content.append(
        Paragraph(
            "DOCUMENT SIMILARITY ANALYSIS REPORT",
            subtitle_style
        )
    )

    # Report details

    file1 = st.session_state.get("last_document1_name", "Document 1")
    file2 = st.session_state.get("last_document2_name", "Document 2")

    report_details = [
        ["Report Generated", datetime.now().strftime("%d %B %Y, %I:%M %p")],
        ["Document 1", escape(file1)],
        ["Document 2", escape(file2)]
    ]

    details_table = Table(
        report_details,
        colWidths=[115, 345]
    )

    details_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF7")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#263445")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DDE8")),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
        ])
    )

    content.append(details_table)

    content.append(Spacer(1, 20))

    # Similarity result

    content.append(
        Paragraph(
            "Overall Similarity Result",
            heading_style
        )
    )

    similarity_table = Table(
        [[f"{similarity:.2f}%"]],
        colWidths=[460],
        rowHeights=[65]
    )

    similarity_table.setStyle(
        TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E8F1FB")),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#17365D")),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 25),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 15),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#A9BED8"))
        ])
    )

    content.append(similarity_table)

    # Statistics

    content.append(
        Paragraph(
            "Comparison Statistics",
            heading_style
        )
    )

    report_data = [
        ["Analysis", "Result"],
        ["Common Words", str(st.session_state.last_common)],
        ["Document 1 Unique Words", str(st.session_state.last_doc1)],
        ["Document 2 Unique Words", str(st.session_state.last_doc2)],
        ["Total Unique Words", str(st.session_state.last_total_unique)]
    ]

    table = Table(
        report_data,
        colWidths=[280, 180]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F1F5F9")
            ]),
            ("PADDING", (0, 0), (-1, -1), 9)
        ])
    )

    content.append(table)

    # Word analysis

    content.append(
        Paragraph(
            "Detailed Word Analysis",
            heading_style
        )
    )

    word_sections = [
        ("Common Words", st.session_state.last_common_words),
        ("Words Only in Document 1", st.session_state.last_unique1),
        ("Words Only in Document 2", st.session_state.last_unique2)
    ]

    for heading, word_list in word_sections:

        content.append(
            Paragraph(
                f"<b>{heading}</b>",
                body_style
            )
        )

        words_text = ", ".join(
            escape(str(word)) for word in word_list
        ) or "None"

        content.append(
            Paragraph(
                words_text,
                body_style
            )
        )

    # Methodology

    content.append(
        Paragraph(
            "Methodology and Interpretation",
            heading_style
        )
    )

    content.append(
        Paragraph(
            "The application uses Jaccard Similarity to measure "
            "the overlap between the unique words in two documents.",
            body_style
        )
    )

    content.append(
        Paragraph(
            "Similarity = (Number of Common Unique Words / "
            "Number of Total Unique Words) x 100",
            body_style
        )
    )

    content.append(
        Paragraph(
            "<b>Important:</b> This score measures exact word overlap "
            "after basic text cleaning. It does not establish plagiarism "
            "and cannot reliably detect paraphrasing or semantic similarity.",
            body_style
        )
    )

    # Footer

    def add_footer(canvas, doc):

        canvas.saveState()

        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))
        canvas.line(45, 32, A4[0] - 45, 32)

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            45,
            20,
            "Text Similarity Studio | Analysis Report"
        )

        canvas.drawRightString(
            A4[0] - 45,
            20,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        content,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------
# HOME PAGE
# --------------------------------

if page == "🏠 Home":

    st.title("📊 Text Similarity Studio")

    st.markdown(
        "### Intelligent Document Similarity Analysis"
    )

    st.write(
        "A Python-based application to compare documents, "
        "measure word similarity and explore detailed text statistics."
    )

    st.divider()

    # Welcome section

    st.subheader("👋 Welcome to Text Similarity Studio")

    st.write(
        "Analyze two documents in seconds. Upload PDF or TXT files, "
        "or paste your own text to discover common and unique words."
    )

    st.divider()

    # Project statistics

    total_comparisons = len(
        st.session_state.get("comparison_history", [])
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total Comparisons",
            total_comparisons
        )

    with col2:
        st.metric(
            "Supported Formats",
            "PDF / TXT"
        )

    with col3:
        st.metric(
            "Analysis Method",
            "Jaccard"
        )

    st.divider()

    # Features

    st.subheader("✨ What Can You Do?")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.subheader("📄 Document Comparison")

            st.write(
                "Upload or paste two documents and calculate "
                "their word similarity percentage."
            )

        with st.container(border=True):

            st.subheader("📈 Analysis Dashboard")

            st.write(
                "Explore common words, unique words, "
                "statistics and interactive charts."
            )

    with col2:

        with st.container(border=True):

            st.subheader("📜 Comparison History")

            st.write(
                "View your previous comparisons and "
                "track similarity results."
            )

        with st.container(border=True):

            st.subheader("📥 Download Reports")

            st.write(
                "Export your analysis as PDF and CSV reports."
            )

    st.divider()

    # How to use

    st.subheader("🚀 How to Use This Application")

    st.markdown(
        """
        1. Open **Document Comparison** from the sidebar.
        2. Upload two PDF/TXT files or paste your text.
        3. Click **Compare Documents**.
        4. Explore the results and charts.
        5. Visit the Analysis Dashboard for detailed statistics.
        6. Download your PDF or CSV report.
        """
    )

    st.divider()

    st.caption(
        "Developed using Python, Streamlit, Pandas, Plotly and ReportLab."
    )

    st.info(
        "Note: Similarity is calculated using Jaccard similarity "
        "on unique words. It measures word overlap, not proof of plagiarism."
    )

# --------------------------------
# DOCUMENT COMPARISON PAGE
# --------------------------------

if page == "📄 Document Comparison":

    st.header("📄 Document Comparison")

    st.write(
        "Paste your text or upload TXT and PDF files "
        "to compare two documents."
    )

    st.info(
        "You can upload files or directly paste text below."
    )


    # --------------------------------
    # SAMPLE DOCUMENT BUTTONS
    # --------------------------------

    st.subheader("🧪 Try Sample Documents")

    sample_col1, sample_col2 = st.columns(2)

    with sample_col1:

        if st.button("Load Sample 1"):

            st.session_state.document1_input = sample_document1
            st.session_state.document2_input = sample_document2

            st.session_state.document1_saved = sample_document1
            st.session_state.document2_saved = sample_document2

            st.rerun()

    with sample_col2:

        if st.button("Load Sample 2"):

            st.session_state.document1_input = sample_document1
            st.session_state.document2_input = sample_document3

            st.session_state.document1_saved = sample_document1
            st.session_state.document2_saved = sample_document3

            st.rerun()


    col1, col2 = st.columns(2)

    with col1:

        st.subheader("📘 Document 1")

        st.file_uploader(
            "Upload first document",
            type=["txt", "pdf"],
            key="file1_upload",
            on_change=load_document1
        )

        text1 = st.text_area(
            "Document 1 text:",
            height=250,
            key="document1_input",
            on_change=save_document1
        )

    with col2:

        st.subheader("📗 Document 2")

        st.file_uploader(
            "Upload second document",
            type=["txt", "pdf"],
            key="file2_upload",
            on_change=load_document2
        )

        text2 = st.text_area(
            "Document 2 text:",
            height=250,
            key="document2_input",
            on_change=save_document2
        )

    chart_type = st.selectbox(
        "Choose chart type:",
        ["Bar Chart", "Donut Chart"]
    )

    if st.button("🔍 Compare Documents", type="primary"):

        if not text1.strip() or not text2.strip():

            st.error("Please provide both documents.")

        else:

            words1 = clean_text(text1)
            words2 = clean_text(text2)

            if not words1 or not words2:

                st.error("Both documents must contain readable text.")

            else:

                similarity = calculate_similarity(words1, words2)

                set1 = set(words1)
                set2 = set(words2)

                common_words = set1.intersection(set2)

                unique1 = set1 - set2
                unique2 = set2 - set1

                st.session_state.last_similarity = similarity
                st.session_state.last_common = len(common_words)
                st.session_state.last_doc1 = len(set1)
                st.session_state.last_doc2 = len(set2)


                # Save detailed results for Analysis Dashboard

                st.session_state.last_common_words = sorted(common_words)
                st.session_state.last_unique1 = sorted(unique1)
                st.session_state.last_unique2 = sorted(unique2)

                st.session_state.last_total_unique = len(set1.union(set2))
                st.session_state.analysis_available = True

                file1 = st.session_state.get("file1_upload")
                file2 = st.session_state.get("file2_upload")

                document1_name = file1.name if file1 else "Pasted Text / Sample"
                document2_name = file2.name if file2 else "Pasted Text / Sample"

                st.session_state.last_document1_name = document1_name
                st.session_state.last_document2_name = document2_name

                st.session_state.comparison_history.append({
                    "Comparison": len(st.session_state.comparison_history) + 1,
                    "Document 1": document1_name,
                    "Document 2": document2_name,
                    "Similarity (%)": round(similarity, 2),
                    "Common Words": len(common_words),
                    "Document 1 Words": len(set1),
                    "Document 2 Words": len(set2)
                })
                st.divider()

                st.subheader("📊 Comparison Result")

                st.metric(
                    "Text Similarity",
                    f"{similarity:.2f}%"
                )

                if similarity == 100:

                    st.error(
                        "⚠️ 100% MATCH! Both documents have "
                        "identical sets of unique words."
                    )

                elif similarity >= similarity_threshold:
                    st.warning(
                        f"High word similarity detected! "
                        f"The result is above your {similarity_threshold}% threshold."
                    )

                else:

                    st.success("Low word similarity detected.")

                st.divider()

                st.subheader("Detailed Word Analysis")

                c1, c2, c3 = st.columns(3)

                c1.metric("Common Words", len(common_words))
                c2.metric("Document 1 Words", len(set1))
                c3.metric("Document 2 Words", len(set2))

                w1, w2, w3 = st.columns(3)

                with w1:
                    st.write("**Common Words**")
                    st.write(", ".join(sorted(common_words)) or "None")

                with w2:
                    st.write("**Only in Document 1**")
                    st.write(", ".join(sorted(unique1)) or "None")

                with w3:
                    st.write("**Only in Document 2**")
                    st.write(", ".join(sorted(unique2)) or "None")


                # --------------------------------
                # INTERACTIVE COMPARISON CHART
                # --------------------------------

                st.divider()

                st.subheader("📈 Visual Word Analysis")

                chart_data = pd.DataFrame({
                    "Word Category": [
                        "Common Words",
                        "Only in Document 1",
                        "Only in Document 2"
                    ],
                    "Number of Words": [
                        len(common_words),
                        len(unique1),
                        len(unique2)
                    ]
                })

                if chart_type == "Bar Chart":

                    fig = px.bar(
                        chart_data,
                        x="Word Category",
                        y="Number of Words",
                        color="Word Category",
                        title="Document Word Comparison",
                        text="Number of Words"
                    )

                    fig.update_layout(
                        showlegend=False,
                        yaxis_title="Number of Unique Words",
                        xaxis_title="Word Category"
                    )

                else:

                    fig = px.pie(
                        chart_data,
                        names="Word Category",
                        values="Number of Words",
                        hole=0.45,
                        title="Word Distribution"
                    )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

# --------------------------------
# ANALYSIS DASHBOARD
# --------------------------------

if page == "📈 Analysis":

    st.header("📈 Analysis Dashboard")

    st.write(
        "Explore the statistical results of your latest document comparison."
    )

    if st.session_state.get("analysis_available", False):

        similarity = st.session_state.last_similarity

        st.subheader("Comparison Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric("Similarity", f"{similarity:.2f}%")
        col2.metric("Common Words", st.session_state.last_common)
        col3.metric("Total Unique Words", st.session_state.last_total_unique)

        st.divider()

        st.subheader("Document Statistics")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Document 1 Unique Words",
                st.session_state.last_doc1
            )

            st.write("**Words only in Document 1**")

            st.write(
                ", ".join(st.session_state.last_unique1) or "None"
            )

        with col2:

            st.metric(
                "Document 2 Unique Words",
                st.session_state.last_doc2
            )

            st.write("**Words only in Document 2**")

            st.write(
                ", ".join(st.session_state.last_unique2) or "None"
            )

        st.divider()

        st.subheader("Common Words Analysis")

        st.write(
            ", ".join(st.session_state.last_common_words) or "None"
        )

        st.divider()

        st.subheader("📊 Similarity Visualization")

        fig = px.pie(
            values=[similarity, 100 - similarity],
            names=["Similarity", "Difference"],
            hole=0.5,
            title="Similarity Percentage"
        )

        st.plotly_chart(fig, use_container_width=True)

        # --------------------------------
        # DOWNLOAD REPORTS
        # --------------------------------

        st.divider()

        st.header("📥 Download Your Reports")

        report_data = pd.DataFrame({
            "Report Detail": [
                "Document 1",
                "Document 2",
                "Comparison Date",
                "Similarity Percentage",
                "Common Words",
                "Document 1 Unique Words",
                "Document 2 Unique Words",
                "Total Unique Words",
                "Analysis Method"
            ],

            "Result": [
                st.session_state.get("last_document1_name", "Document 1"),
                st.session_state.get("last_document2_name", "Document 2"),
                pd.Timestamp.now().strftime("%d-%m-%Y %H:%M"),
                f"{similarity:.2f}%",
                st.session_state.last_common,
                st.session_state.last_doc1,
                st.session_state.last_doc2,
                st.session_state.last_total_unique,
                "Jaccard Similarity"
            ]
        })

        csv_data = report_data.to_csv(index=False)

        col1, col2 = st.columns(2)

        with col1:

            st.download_button(
                "📊 Download CSV Report",
                data=csv_data,
                file_name="similarity_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:

            pdf_data = generate_pdf_report()

            st.download_button(
                "📄 Download PDF Report",
                data=pdf_data,
                file_name="similarity_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    else:

        st.info(
            "No comparison results available. "
            "Go to Document Comparison and compare two documents first."
        )

# --------------------------------
# COMPARISON HISTORY
# --------------------------------

if page == "📜 Comparison History":

    st.header("📜 Comparison History")

    st.write(
        "View the results of your previous document comparisons."
    )

    if st.session_state.comparison_history:

        history_df = pd.DataFrame(
            st.session_state.comparison_history
        )

        st.subheader("Previous Comparisons")

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("📊 Similarity Trend")

        fig = px.line(
            history_df,
            x="Comparison",
            y="Similarity (%)",
            markers=True,
            title="Similarity Across Previous Comparisons"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        csv_history = history_df.to_csv(index=False)

        st.download_button(
            "📥 Download Comparison History",
            data=csv_history,
            file_name="comparison_history.csv",
            mime="text/csv"
        )

        if st.button("🗑️ Clear Comparison History"):
            st.session_state.comparison_history = []
            st.rerun()

    else:

        st.info(
            "No comparison history available yet. "
            "Compare two documents first to see your results here."
        )