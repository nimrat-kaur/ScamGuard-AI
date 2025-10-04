"""
ScamGuard Web Interface
Clean Streamlit app for scam detection
"""

import streamlit as st
import pandas as pd
from detector import detect, detect_batch

st.set_page_config(page_title="ScamGuard", layout="wide")
st.title("ScamGuard - AI Scam Detection System")

mode = st.radio("Select Detection Mode:", ["Single Message", "Batch Messages"])

if mode == "Single Message":
    st.subheader("Single Message Analysis")
    
    message = st.text_area(
        "Enter message to analyze:", 
        height=100, 
        placeholder="Paste suspicious message here..."
    )
    
    if st.button("Analyze Message"):
        if message:
            with st.spinner("Analyzing message..."):
                result = detect(message)
                
            st.subheader("Results")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Verdict", result["label"])
            with col2:
                st.metric("Confidence", f"{result['confidence']*100:.1f}%")
            with col3:
                st.metric("Type", result["scam_type"])
            
            if result["label"] == "Scam":
                st.error(f"Scam Detected: {result['reason']}")
                st.warning("Security Advice: Do not click any links or share personal information.")
            else:
                st.success(f"Likely Safe: {result['reason']}")
            
            st.progress(result['confidence'])
        else:
            st.warning("Please enter a message to analyze")

else:
    st.subheader("Batch Message Analysis")
    
    st.write("Enter multiple messages (one per line):")
    batch_input = st.text_area(
        "Messages:", 
        height=200,
        placeholder="Message 1\nMessage 2\nMessage 3\n..."
    )
    
    if st.button("Analyze Batch"):
        if batch_input:
            messages = [msg.strip() for msg in batch_input.split('\n') if msg.strip()]
            
            if messages:
                with st.spinner(f"Analyzing {len(messages)} messages..."):
                    results = detect_batch(messages)
                
                scam_count = sum(1 for r in results if r["label"] == "Scam")
                safe_count = len(messages) - scam_count
                
                st.subheader("Batch Results Summary")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Messages", len(messages))
                with col2:
                    st.metric("Scams Detected", scam_count)
                with col3:
                    st.metric("Safe Messages", safe_count)
                
                try:
                    results_df = pd.DataFrame(results)
                    results_df["Message"] = messages
                    results_df["Message_Preview"] = results_df["Message"].str[:50] + "..."
                    
                    st.subheader("Detailed Results")
                    display_columns = ["Message_Preview", "label", "confidence", "scam_type", "reason"]
                    st.dataframe(results_df[display_columns])
                except:
                    st.subheader("Detailed Results")
                    for i, (msg, result) in enumerate(zip(messages, results), 1):
                        with st.expander(f"Message {i}: {msg[:50]}..."):
                            st.write(f"Verdict: {result['label']}")
                            st.write(f"Confidence: {result['confidence']*100:.1f}%")
                            st.write(f"Type: {result['scam_type']}")
                            st.write(f"Reason: {result['reason']}")
                
                scam_messages = [
                    (msg, result) for msg, result in zip(messages, results) 
                    if result["label"] == "Scam"
                ]
                
                if scam_messages:
                    st.subheader(f"Scam Messages Found ({len(scam_messages)})")
                    for i, (msg, result) in enumerate(scam_messages, 1):
                        st.write(f"{i}. {msg}")
                        st.write(f"Type: {result['scam_type']}")
                        st.write(f"Confidence: {result['confidence']*100:.1f}%")
                        st.write(f"Reason: {result['reason']}")
                        st.write("---")
            else:
                st.warning("No valid messages found. Please enter at least one message.")
        else:
            st.warning("Please enter messages to analyze")