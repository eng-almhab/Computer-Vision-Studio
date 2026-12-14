
import numpy as np
import pytest

from src.processing import (
    to_grayscale,
    enhance_image,
    gaussian_filter,
    detect_edges,
    apply_threshold,
    apply_morphology,
)


@pytest.fixture
def sample_image():
    """Create a sample RGB image for testing."""
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    image[25:75, 25:75] = 255
    return image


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
