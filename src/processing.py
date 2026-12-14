
import cv2
import numpy as np


def validate_image(image):
    """Validate an input image."""
    if not isinstance(image, np.ndarray):
        raise ValueError("Input must be a NumPy array.")

    if image.size == 0:
        raise ValueError("Image cannot be empty.")

    if image.dtype != np.uint8:
        raise ValueError("Image must have uint8 data type.")

    if image.ndim not in (2, 3):
        raise ValueError("Image must be grayscale or color.")

    if image.ndim == 3 and image.shape[2] not in (3, 4):
        raise ValueError("Image must have 3 or 4 channels.")

    return image


def to_grayscale(image):
    validate_image(image)

    if image.ndim == 2:
        return image.copy()

    if image.shape[2] == 4:
        return cv2.cvtColor(image, cv2.COLOR_RGBA2GRAY)

    return cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)


def enhance_image(image, brightness=0, contrast=1.0):
    validate_image(image)

    if not -100 <= brightness <= 100:
        raise ValueError("Brightness must be between -100 and 100.")

    if not 0.0 <= contrast <= 3.0:
        raise ValueError("Contrast must be between 0 and 3.")

    return cv2.convertScaleAbs(
        image,
        alpha=contrast,
        beta=brightness
    )


def gaussian_filter(image, kernel_size=5):
    validate_image(image)

    if kernel_size < 1 or kernel_size % 2 == 0:
        raise ValueError("Kernel size must be a positive odd number.")

    return cv2.GaussianBlur(
        image,
        (kernel_size, kernel_size),
        0
    )


def detect_edges(image, low_threshold=100, high_threshold=200):
    validate_image(image)

    if not (0 <= low_threshold < high_threshold <= 255):
        raise ValueError("Invalid Canny thresholds.")

    gray = to_grayscale(image)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    return cv2.Canny(
        blurred,
        low_threshold,
        high_threshold
    )


def apply_threshold(image, threshold=127):
    validate_image(image)

    if not 0 <= threshold <= 255:
        raise ValueError("Threshold must be between 0 and 255.")

    gray = to_grayscale(image)

    _, result = cv2.threshold(
        gray,
        threshold,
        255,
        cv2.THRESH_BINARY
    )

    return result


def apply_morphology(image, operation="open", kernel_size=3):
    validate_image(image)

    if kernel_size < 1 or kernel_size % 2 == 0:
        raise ValueError("Kernel size must be a positive odd number.")

    gray = to_grayscale(image)

    kernel = np.ones(
        (kernel_size, kernel_size),
        np.uint8
    )

    operations = {
        "erode": cv2.MORPH_ERODE,
        "dilate": cv2.MORPH_DILATE,
        "open": cv2.MORPH_OPEN,
        "close": cv2.MORPH_CLOSE
    }

    if operation not in operations:
        raise ValueError("Unsupported morphology operation.")

    return cv2.morphologyEx(
        gray,
        operations[operation],
        kernel
    )


def count_objects(image, min_area=100):
    validate_image(image)

    if min_area < 0:
        raise ValueError("Minimum area cannot be negative.")

    binary = apply_threshold(image)

    contours, _ = cv2.findContours(
        binary,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    valid_contours = [
        contour for contour in contours
        if cv2.contourArea(contour) >= min_area
    ]

    result = cv2.cvtColor(binary, cv2.COLOR_GRAY2RGB)

    cv2.drawContours(
        result,
        valid_contours,
        -1,
        (0, 255, 0),
        2
    )

    return result, len(valid_contours)


def order_points(points):
    """Order four points: top-left, top-right, bottom-right, bottom-left."""

    points = np.asarray(points, dtype=np.float32)

    ordered = np.zeros((4, 2), dtype=np.float32)

    sums = points.sum(axis=1)
    differences = np.diff(points, axis=1)

    ordered[0] = points[np.argmin(sums)]
    ordered[2] = points[np.argmax(sums)]
    ordered[1] = points[np.argmin(differences)]
    ordered[3] = points[np.argmax(differences)]

    return ordered


def document_scanner(image):
    """Detect document boundaries and correct perspective."""

    validate_image(image)

    # Convert input to RGB
    if image.ndim == 2:
        color = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)

    elif image.shape[2] == 4:
        color = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)

    else:
        color = image.copy()

    original = color.copy()

    height, width = color.shape[:2]

    # Resize image for faster detection
    scale = 800.0 / max(height, width)

    if scale < 1:
        resized = cv2.resize(
            color,
            (int(width * scale), int(height * scale))
        )
    else:
        resized = color.copy()

    # Convert to grayscale
    gray = cv2.cvtColor(
        resized,
        cv2.COLOR_RGB2GRAY
    )

    # Improve contrast
    gray = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    ).apply(gray)

    blurred = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    edges = cv2.Canny(
        blurred,
        30,
        150
    )

    # Connect broken edges
    edge_kernel = np.ones((5, 5), np.uint8)

    edges = cv2.morphologyEx(
        edges,
        cv2.MORPH_CLOSE,
        edge_kernel
    )

    contours, _ = cv2.findContours(
        edges,
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE
    )

    contours = sorted(
        contours,
        key=cv2.contourArea,
        reverse=True
    )

    document = None

    # First method: detect document using edges
    for contour in contours[:30]:

        perimeter = cv2.arcLength(
            contour,
            True
        )

        approximation = cv2.approxPolyDP(
            contour,
            0.02 * perimeter,
            True
        )

        if len(approximation) == 4:

            area = cv2.contourArea(approximation)

            if area > resized.shape[0] * resized.shape[1] * 0.10:

                document = approximation.reshape(4, 2)
                break

    # Second method: detect bright paper using HSV
    if document is None:

        hsv = cv2.cvtColor(
            resized,
            cv2.COLOR_RGB2HSV
        )

        lower_white = np.array(
            [0, 0, 140],
            dtype=np.uint8
        )

        upper_white = np.array(
            [180, 50, 255],
            dtype=np.uint8
        )

        paper_mask = cv2.inRange(
            hsv,
            lower_white,
            upper_white
        )

        paper_kernel = cv2.getStructuringElement(
            cv2.MORPH_RECT,
            (21, 21)
        )

        paper_mask = cv2.morphologyEx(
            paper_mask,
            cv2.MORPH_CLOSE,
            paper_kernel
        )

        contours, _ = cv2.findContours(
            paper_mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        contours = sorted(
            contours,
            key=cv2.contourArea,
            reverse=True
        )

        for contour in contours[:10]:

            perimeter = cv2.arcLength(
                contour,
                True
            )

            approximation = cv2.approxPolyDP(
                contour,
                0.03 * perimeter,
                True
            )

            area = cv2.contourArea(contour)

            if (
                len(approximation) == 4
                and area > resized.shape[0] * resized.shape[1] * 0.10
            ):

                document = approximation.reshape(4, 2)
                break

    # Check document detection
    if document is None:

        raise ValueError(
            "Document boundary not found. "
            "Try improving the lighting or image background."
        )

    # Restore original image coordinates
    if scale < 1:
        document = document / scale

    # Order document corners
    rect = order_points(document)

    top_left, top_right, bottom_right, bottom_left = rect

    # Calculate output dimensions
    width_a = np.linalg.norm(
        bottom_right - bottom_left
    )

    width_b = np.linalg.norm(
        top_right - top_left
    )

    height_a = np.linalg.norm(
        top_right - bottom_right
    )

    height_b = np.linalg.norm(
        top_left - bottom_left
    )

    max_width = int(max(width_a, width_b))
    max_height = int(max(height_a, height_b))

    if max_width < 2 or max_height < 2:
        raise ValueError("Invalid document dimensions.")

    # Destination points
    destination = np.array([
        [0, 0],
        [max_width - 1, 0],
        [max_width - 1, max_height - 1],
        [0, max_height - 1]
    ], dtype=np.float32)

    # Perspective transformation
    matrix = cv2.getPerspectiveTransform(
        rect.astype(np.float32),
        destination
    )

    scanned = cv2.warpPerspective(
        original,
        matrix,
        (max_width, max_height)
    )

    return scanned
