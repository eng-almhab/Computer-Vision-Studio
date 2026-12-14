# Computer Vision Studio

## Project Overview
Computer Vision Studio is an interactive image processing application developed using Python, OpenCV, NumPy, and Gradio.

The application allows users to upload images, apply image processing operations, visualize results, measure processing time, and export processed images.

## Technologies Used
- Python
- OpenCV
- NumPy
- Gradio
- Pytest
- Git

## Project Features

1. Image Upload
2. Grayscale Conversion
3. Brightness and Contrast Enhancement
4. Gaussian Blur Filtering
5. Canny Edge Detection
6. Binary Thresholding
7. Morphological Operations
8. Object Counting
9. Before and After Image Comparison
10. Processing Time Measurement
11. Export Processed Images
12. Document Scanner using Boundary Detection and Perspective Transformation

## Project Structure

```text
computer-vision-studio/
│
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── controller.py
│   └── processing.py
│
├── tests/
│   ├── __init__.py
│   └── test_processing.py
│
├── outputs/
├── docs/
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run the Application

```powershell
python -m src.app
```

Open the following address in your browser:

```text
http://127.0.0.1:7860
```

## Run Tests

```powershell
python -m pytest -v
```

## Software Architecture

The project consists of three main layers:

- **User Interface:** Gradio interface for image upload, controls, and visualization.
- **Application Controller:** Validates input, selects operations, and measures execution time.
- **Computer Vision Engine:** Performs image processing operations using OpenCV and NumPy.

## Testing

The project includes 19 automated tests covering:

- Grayscale conversion.
- Image enhancement.
- Gaussian filtering.
- Edge detection.
- Thresholding.
- Morphological operations.
- Image validation and invalid inputs.
- Object counting.
- Point ordering for document scanning.
- Document scanner detection and error handling.
- Application controller operations.
- Image export.

Run the tests using:

```powershell
python -m pytest -v
```

**Test Results:** 19 passed.


## Output

Processed images are saved in the `outputs` directory and can be downloaded through the application interface.
