import numpy as np
import pytest

from app.algorithms.correlation import (
    build_covariance_matrix
)


def test_covariance_matrix():

    result = build_covariance_matrix(
        [0.01, 0.02, 0.015],
        [
            [1.0, -0.3, -0.2],
            [-0.3, 1.0, 0.6],
            [-0.2, 0.6, 1.0]
        ]
    )

    expected = np.array([
        [0.0001, -0.00006, -0.00003],
        [-0.00006, 0.0004, 0.00018],
        [-0.00003, 0.00018, 0.000225]
    ])

    assert np.allclose(result, expected)


def test_invalid_dimensions():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, 0.02],
            [[1.0]]
        )


def test_invalid_correlation():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, 0.02],
            [
                [1.0, 1.5],
                [1.5, 1.0]
            ]
        )


def test_asymmetric_matrix():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, 0.02],
            [
                [1.0, 0.3],
                [0.5, 1.0]
            ]
        )


def test_invalid_diagonal():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, 0.02],
            [
                [0.5, 0.3],
                [0.3, 1.0]
            ]
        )


def test_non_positive_semidefinite_matrix():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, 0.02, 0.015],
            [
                [1.0, 0.9, 0.9],
                [0.9, 1.0, -0.9],
                [0.9, -0.9, 1.0]
            ]
        )


def test_negative_standard_deviation():

    with pytest.raises(ValueError):
        build_covariance_matrix(
            [0.01, -0.02],
            [
                [1.0, 0.3],
                [0.3, 1.0]
            ]
        )