import html
import streamlit as st
import app, better

st.set_page_config(page_title="Ask the curriculum", page_icon="📘")
st.markdown("""<style>
header, footer {visibility: hidden;}
.block-container {max-width: 46rem; padding-top: 2rem;}
.band {background:#14406b; color:#fff; padding:1.4rem 1.6rem; border-bottom:6px solid #f2c94c;}
.band h1 {color:#fff; margin:0; padding:0; font-size:2rem;}
.band p {margin:.4rem 0 0;}
.source {background:#fff6cc; border-left:4px solid #f2c94c; padding:.8rem 1rem; line-height:1.6;}
</style>
<div class="band"><h1>Ask the curriculum</h1>
<p>B.Tech AI and Data Science. Every answer comes with pages you can check. Works without internet.</p></div>""",
            unsafe_allow_html=True)

docs = st.cache_resource(show_spinner="Reading the document...")(better.load)()

st.write("")
for example in ["What are the practicals in Workshop Manufacturing Practices in semester 2?",
                "What are the experiments in Chemistry in semester 2?",
                "What is the hostel fee?"]:
    if st.button(example, use_container_width=True):
        st.session_state.q = example
q = st.text_input("Or type your own question", key="q")

if q:
    with st.spinner("Searching the document and writing the answer..."):
        out, hits, secs = app.answer(q, docs)
    st.subheader("Answer")
    st.write(out)
    st.caption(f"Took {secs:.0f} seconds on this laptop. It can be wrong, so check the pages.")
    st.subheader("Passages it read")
    for c in hits:
        with st.expander(f"Page {c['page']}"):
            st.markdown(f"<div class='source'>{html.escape(c['text'])}</div>", unsafe_allow_html=True)
