
import time
import numpy as np

from src import processing


def process_image(image, operation, parameters=None):
    """Validate input, execute the selected operation, and measure time."""

    if image is None:
        raise ValueError("Please upload an image.")

    image = np.asarray(image)

    processing.validate_image(image)

    if parameters is None:
        parameters = {}

    operations = {
        "Grayscale": processing.to_grayscale,
        "Enhancement": processing.enhance_image,
        "Gaussian Blur": processing.gaussian_filter,
        "Edge Detection": processing.detect_edges,
        "Thresholding": processing.apply_threshold,
        "Morphology": processing.apply_morphology,
        "Object Counting": processing.count_objects,
        "Document Scanner": processing.document_scanner,
    }

    if operation not in operations:
        raise ValueError("Unsupported image processing operation.")

    start_time = time.perf_counter()

    result = operations[operation](image, **parameters)

    object_count = None

    if operation == "Object Counting":
        result, object_count = result

    elapsed_time = time.perf_counter() - start_time

    return result, elapsed_time, object_count
