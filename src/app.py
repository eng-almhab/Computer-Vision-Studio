
import gradio as gr
import os
import cv2
import numpy as np

from src.controller import process_image


def run_processing(
    image, operation, brightness, contrast,
    kernel_size, low_threshold, high_threshold,
    threshold, morphology_operation
):
    try:
        if image is None:
            raise ValueError("Please upload an image first.")

        parameters = {}

        if operation == "Enhancement":
            parameters = {
                "brightness": brightness,
                "contrast": contrast
            }

        elif operation == "Gaussian Blur":
            parameters = {"kernel_size": int(kernel_size)}

        elif operation == "Edge Detection":
            parameters = {
                "low_threshold": int(low_threshold),
                "high_threshold": int(high_threshold)
            }

        elif operation == "Thresholding":
            parameters = {"threshold": int(threshold)}

        elif operation == "Morphology":
            parameters = {
                "operation": morphology_operation,
                "kernel_size": int(kernel_size)
            }

        result, elapsed, object_count = process_image(
            image, operation, parameters
        )

        status = "Processing time: {:.5f} seconds".format(elapsed)

        if object_count is not None:
            status += "\nDetected objects: {}".format(object_count)

        os.makedirs("outputs", exist_ok=True)

        output_path = os.path.abspath(
            os.path.join("outputs", "processed_image.png")
        )

        if result.ndim == 2:
            saved_image = result
        else:
            saved_image = cv2.cvtColor(
                result, cv2.COLOR_RGB2BGR
            )

        if not cv2.imwrite(output_path, saved_image):
            raise ValueError("Could not save the processed image.")

        return image, result, status, output_path

    except Exception as error:
        return image, None, "Error: {}".format(error), None


with gr.Blocks(title="Computer Vision Studio") as demo:

    gr.Markdown("# Computer Vision Studio")
    gr.Markdown("Interactive Image Processing Application")

    input_image = gr.Image(
        label="Original Image",
        type="numpy"
    )

    operation = gr.Dropdown(
        choices=[
            "Grayscale",
            "Enhancement",
            "Gaussian Blur",
            "Edge Detection",
            "Thresholding",
            "Morphology",
            "Object Counting",
            "Document Scanner"
        ],
        value="Grayscale",
        label="Select Operation"
    )

    with gr.Accordion("Processing Parameters", open=True):

        brightness = gr.Slider(
            -100, 100, value=0,
            label="Brightness"
        )

        contrast = gr.Slider(
            0, 3, value=1,
            label="Contrast"
        )

        kernel_size = gr.Slider(
            1, 21, value=5, step=2,
            label="Kernel Size"
        )

        low_threshold = gr.Slider(
            0, 255, value=100,
            label="Canny Low Threshold"
        )

        high_threshold = gr.Slider(
            1, 255, value=200,
            label="Canny High Threshold"
        )

        threshold = gr.Slider(
            0, 255, value=127,
            label="Binary Threshold"
        )

        morphology_operation = gr.Dropdown(
            choices=["erode", "dilate", "open", "close"],
            value="open",
            label="Morphology Operation"
        )

    process_button = gr.Button(
        "Process Image",
        variant="primary"
    )

    with gr.Row():
        original_output = gr.Image(
            label="Before Processing"
        )

        processed_output = gr.Image(
            label="After Processing"
        )

    status = gr.Textbox(
        label="Processing Results",
        interactive=False
    )

    download_file = gr.File(
        label="Download Processed Image"
    )

    process_button.click(
        fn=run_processing,
        inputs=[
            input_image,
            operation,
            brightness,
            contrast,
            kernel_size,
            low_threshold,
            high_threshold,
            threshold,
            morphology_operation
        ],
        outputs=[
            original_output,
            processed_output,
            status,
            download_file
        ]
    )


if __name__ == "__main__":
    demo.launch()
