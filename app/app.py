
import streamlit as st
import cv2
import os
import tempfile
import pandas as pd

from detector import process_video

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Motorway Wrong-Way Detection",
    page_icon="🚗",
    layout="wide"
)

# ---------------- MAIN DASHBOARD ----------------

st.title("🚗 Motorway Wrong-Way Detection System")

st.markdown("### Video-Based Traffic Monitoring Dashboard")

st.write(
    "Upload a motorway video to detect moving vehicles, "
    "track their movement and identify potential wrong-way driving."
)

st.divider()

# ---------------- VIDEO UPLOAD ----------------

st.subheader("📁 Upload Motorway Video")

uploaded_file = st.file_uploader(
    "Choose a video",
    type=["mp4", "avi", "mov"]
)

if uploaded_file is not None:

    st.success("Video uploaded successfully!")

    # Save uploaded video
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp4"
    ) as input_file:

        input_file.write(uploaded_file.getvalue())
        input_path = input_file.name

    # ---------------- ORIGINAL VIDEO ----------------

    st.subheader("🎥 Original Video")

    st.video(uploaded_file.getvalue())

    st.divider()

    # ---------------- FRAME VIEWER ----------------

    st.subheader("🖼️ Road Frame Viewer")

    cap = cv2.VideoCapture(input_path)

    if cap.isOpened():

        total_frames = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        fps = cap.get(cv2.CAP_PROP_FPS)

        if total_frames > 0:

            selected_frame = st.slider(
                "Select a video frame",
                min_value=0,
                max_value=total_frames - 1,
                value=0
            )

            cap.set(
                cv2.CAP_PROP_POS_FRAMES,
                selected_frame
            )

            ret, frame = cap.read()

            if ret:

                frame_rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                st.image(
                    frame_rgb,
                    caption=f"Frame Number: {selected_frame}",
                    use_container_width=True
                )

            else:
                st.warning("Could not read selected frame.")

            st.info(
                f"Total Frames: {total_frames} | FPS: {fps:.2f}"
            )

        else:
            st.warning("No frames found in video.")

    else:
        st.error("Could not open video.")

    cap.release()

    st.divider()

    # ---------------- DIRECTION SETTINGS ----------------

    st.subheader("🛣️ Carriageway Direction Settings")

    col1, col2 = st.columns(2)

    with col1:

        direction_1 = st.selectbox(
            "Carriageway 1 - Allowed Direction",
            ["Left to Right", "Right to Left"]
        )

    with col2:

        direction_2 = st.selectbox(
            "Carriageway 2 - Allowed Direction",
            ["Left to Right", "Right to Left"]
        )

    st.success("Traffic direction settings selected!")

    st.divider()

    # ---------------- VEHICLE DETECTION ----------------

    st.subheader("🚦 Vehicle Detection")

    if st.button("▶ Start Detection", type="primary"):

        output_path = os.path.join(
            tempfile.gettempdir(),
            "processed_motorway.mp4"
        )

        try:

            with st.spinner(
                "Detecting and tracking vehicles... Please wait."
            ):

                total, detections, warnings, log_path = process_video(
                    input_path,
                    output_path,
                    direction_1,
                    direction_2
                )

            st.success("Video processing completed!")

            # ---------------- METRICS ----------------

            st.subheader("📊 Detection Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Frames",
                total
            )

            col2.metric(
                "Object Detections",
                detections
            )

            col3.metric(
                "Potential Wrong-Way Alerts",
                warnings
            )

            st.divider()

            # ---------------- PROCESSED VIDEO ----------------

            st.subheader("🎬 Processed Video")

            if os.path.exists(output_path):

                st.video(output_path)

                with open(output_path, "rb") as file:

                    st.download_button(
                        "⬇ Download Processed Video",
                        data=file.read(),
                        file_name="processed_motorway.mp4",
                        mime="video/mp4"
                    )

            st.divider()

            # ---------------- DETECTION LOG ----------------

            st.subheader("📋 Wrong-Way Detection Log")

            if os.path.exists(log_path):

                log_data = pd.read_csv(log_path)

                if not log_data.empty:

                    st.dataframe(
                        log_data,
                        use_container_width=True
                    )

                    with open(log_path, "rb") as file:

                        st.download_button(
                            "⬇ Download Detection Log (CSV)",
                            data=file.read(),
                            file_name="wrong_way_detection_log.csv",
                            mime="text/csv"
                        )

                else:

                    st.info(
                        "No potential wrong-way alerts were recorded."
                    )

        except Exception as error:

            st.error(f"Processing Error: {error}")

        finally:

            if os.path.exists(input_path):
                os.remove(input_path)
