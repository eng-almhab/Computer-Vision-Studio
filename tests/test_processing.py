
import os
import cv2
import numpy as np
import pytest

from src.processing import (
    to_grayscale,
    enhance_image,
    gaussian_filter,
    detect_edges,
    apply_threshold,
    apply_morphology,
    count_objects,
    order_points,
    document_scanner,
)
from src.controller import process_image


@pytest.fixture
def sample_image():
    """Create a sample RGB image for testing."""
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    image[25:75, 25:75] = 255
    return image


@pytest.fixture
def two_objects_image():
    """Create an image containing two separate white objects."""
    image = np.zeros((200, 200, 3), dtype=np.uint8)
    image[20:70, 20:70] = 255
    image[110:160, 110:160] = 255
    return image


@pytest.fixture
def document_image():
    """Create a synthetic image containing a white document."""
    image = np.zeros((300, 400, 3), dtype=np.uint8)
    image[:] = (30, 30, 30)
    cv2.rectangle(image, (60, 40), (340, 260), (255, 255, 255), -1)
    return image


# Original tests

def test_grayscale_output_shape(sample_image):
    result = to_grayscale(sample_image)
    assert result.shape == (100, 100)


def test_enhance_image_output_shape(sample_image):
    result = enhance_image(sample_image, brightness=20, contrast=1.5)
    assert result.shape == sample_image.shape


def test_gaussian_filter_output_shape(sample_image):
    result = gaussian_filter(sample_image, kernel_size=5)
    assert result.shape == sample_image.shape


def test_detect_edges_output_shape(sample_image):
    result = detect_edges(sample_image)
    assert result.shape == (100, 100)


def test_threshold_output_values(sample_image):
    result = apply_threshold(sample_image)
    assert set(np.unique(result)).issubset({0, 255})


def test_morphology_output_shape(sample_image):
    result = apply_morphology(sample_image, operation="open")
    assert result.shape == (100, 100)


def test_empty_image_raises_error():
    image = np.array([], dtype=np.uint8)

    with pytest.raises(ValueError):
        to_grayscale(image)


def test_invalid_canny_thresholds_raise_error(sample_image):
    with pytest.raises(ValueError):
        detect_edges(sample_image, 200, 100)


def test_invalid_morphology_operation_raises_error(sample_image):
    with pytest.raises(ValueError):
        apply_morphology(sample_image, operation="invalid")


# Object counting tests

def test_count_objects_detects_two_objects(two_objects_image):
    result, count = count_objects(two_objects_image, min_area=100)

    assert count == 2
    assert result.shape == two_objects_image.shape


def test_count_objects_rejects_negative_area(sample_image):
    with pytest.raises(ValueError):
        count_objects(sample_image, min_area=-1)


# Document scanner tests

def test_order_points_returns_four_ordered_points():
    points = np.array([
        [200, 200],
        [50, 50],
        [50, 200],
        [200, 50]
    ], dtype=np.float32)

    result = order_points(points)

    expected = np.array([
        [50, 50],
        [200, 50],
        [200, 200],
        [50, 200]
    ], dtype=np.float32)

    np.testing.assert_array_equal(result, expected)


def test_document_scanner_detects_document(document_image):
    result = document_scanner(document_image)

    assert isinstance(result, np.ndarray)
    assert result.ndim == 3
    assert result.shape[2] == 3
    assert result.shape[0] > 100
    assert result.shape[1] > 100


def test_document_scanner_rejects_image_without_document():
    image = np.zeros((300, 400, 3), dtype=np.uint8)

    with pytest.raises(ValueError):
        document_scanner(image)


# Controller tests

def test_controller_grayscale_operation(sample_image):
    result, elapsed, object_count = process_image(
        sample_image,
        "Grayscale"
    )

    assert result.shape == (100, 100)
    assert elapsed >= 0
    assert object_count is None


def test_controller_object_counting(two_objects_image):
    result, elapsed, object_count = process_image(
        two_objects_image,
        "Object Counting"
    )

    assert result.shape == two_objects_image.shape
    assert elapsed >= 0
    assert object_count == 2


def test_controller_rejects_unsupported_operation(sample_image):
    with pytest.raises(ValueError):
        process_image(sample_image, "Unsupported Operation")


def test_controller_rejects_missing_image():
    with pytest.raises(ValueError):
        process_image(None, "Grayscale")


# Image export test

def test_run_processing_exports_image(sample_image, tmp_path, monkeypatch):
    from src.app import run_processing

    monkeypatch.chdir(tmp_path)

    original, result, status, output_path = run_processing(
        sample_image,
        "Grayscale",
        0,
        1.0,
        5,
        100,
        200,
        127,
        "open"
    )

    assert original is sample_image
    assert result.shape == (100, 100)
    assert "Processing time" in status
    assert os.path.isfile(output_path)

    saved_image = cv2.imread(output_path, cv2.IMREAD_GRAYSCALE)

    assert saved_image is not None
    assert saved_image.shape == (100, 100)
