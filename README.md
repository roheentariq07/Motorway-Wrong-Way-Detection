# Motorway Wrong-Way Driving Detection System

## 1. Project Overview
The Motorway Wrong-Way Driving Detection System is a video-based traffic monitoring application developed using Python, OpenCV, and Streamlit.

The system processes uploaded motorway videos, detects moving vehicles, tracks their movement, and identifies potential wrong-way driving based on the selected traffic direction.

## 2. Project Objectives
- Detect vehicles in motorway videos.
- Track vehicle movement across video frames.
- Estimate the direction of vehicle movement.
- Identify potential wrong-way driving.
- Generate an annotated video showing detection results.
- Maintain a CSV log of potential wrong-way alerts.

## 3. Technologies Used
- Python
- OpenCV
- NumPy
- Pandas
- Streamlit
- Matplotlib

## 4. Project Features
- Upload motorway videos.
- View the original video.
- Select and view individual video frames.
- Configure allowed traffic directions for two carriageways.
- Detect and track moving vehicles.
- Display potential wrong-way alerts.
- View detection statistics.
- Download the processed video.
- Download detection logs in CSV format.

## 5. Project Structure
```text
Motorway_Wrong_Way_Detection/
│
├── app/
│   ├── app.py
│   └── detector.py
│
├── input_videos/
│
├── outputs/
│   ├── processed_videos/
│   ├── detection_logs/
│   └── warning_frames/
│
├── requirements.txt
└── README.md
```

## 6. Installation

Install the required Python libraries:

```bash
pip install -r requirements.txt
```

## 7. How to Run

Open the terminal in the main project folder and run:

```bash
python -m streamlit run app/app.py
```

The application will open in your web browser.

## 8. How to Use
1. Upload a motorway video.
2. View the original video.
3. Select a frame using the frame slider.
4. Set the allowed direction for each carriageway.
5. Click the Start Detection button.
6. View vehicle detection results and potential alerts.
7. Download the processed video and CSV detection log.

## 9. Limitations
- Detection performance depends on video quality and camera angle.
- Vehicle tracking may be affected by overlapping vehicles.
- Direction estimation is based on detected vehicle movement.
- Alerts indicate potential wrong-way movement and require human verification.

## 10. Future Improvements
- Improve vehicle tracking accuracy.
- Add road-region and lane-based direction analysis.
- Improve wrong-way detection reliability.
- Support real-time traffic monitoring.
- Add more detailed visual reports.

## 11. Project Purpose
This project is developed for educational and academic purposes as a Digital Image Processing project. It demonstrates video processing, background subtraction, object detection, object tracking, and movement analysis.