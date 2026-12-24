"""Tests for delivery_forensics.py — vesper trace detection forensics."""

from __future__ import annotations

import pytest

from no_time_to_die import demo
from no_time_to_die.delivery_forensics import (
    DEFAULT_LOD_SNR,
    SPECTRUM_LIBRARY,
    cosine_similarity,
    decompose_mixture,
    detection_confidence,
    estimate_concentration,
    match_unknown,
    mixture_analysis,
    recovered_dose,
    signal_to_noise,
    vesper_trace_report,
)


class TestSignalToNoise:
    def test_value(self) -> None:
        assert signal_to_noise(9.0, 3.0) == pytest.approx(3.0)

    def test_negative_peak_raises(self) -> None:
        with pytest.raises(ValueError):
            signal_to_noise(-1.0, 1.0)

    def test_nonpositive_noise_raises(self) -> None:
        with pytest.raises(ValueError):
            signal_to_noise(1.0, 0.0)


class TestDetectionConfidence:
    def test_at_lod_half(self) -> None:
        assert detection_confidence(DEFAULT_LOD_SNR, DEFAULT_LOD_SNR) == pytest.approx(0.5)

    def test_strong_signal_high_confidence(self) -> None:
        assert detection_confidence(9.0, DEFAULT_LOD_SNR) > 0.99

    def test_zero_snr_low_confidence(self) -> None:
        assert detection_confidence(0.0, DEFAULT_LOD_SNR) < 0.05

    def test_extreme_gaps_return_the_exact_limits(self) -> None:
        """A LOD far above the signal must not overflow ``math.exp``, and a
        signal far above the LOD must saturate at exactly 1.0."""
        assert detection_confidence(0.0, 1000.0) == 0.0
        assert detection_confidence(1000.0, DEFAULT_LOD_SNR) == 1.0

    def test_negative_snr_raises(self) -> None:
        with pytest.raises(ValueError):
            detection_confidence(-1.0, DEFAULT_LOD_SNR)

    def test_nonpositive_lod_raises(self) -> None:
        with pytest.raises(ValueError):
            detection_confidence(1.0, 0.0)


class TestEstimateConcentration:
    def test_value(self) -> None:
        assert estimate_concentration(9.0, 2.0, 1.0) == pytest.approx(4.0)

    def test_signal_below_the_intercept_clamps_to_zero(self) -> None:
        """The clamp is at the calibration intercept, not the LOD."""
        assert estimate_concentration(0.5, 2.0, 1.0) == 0.0
        # Exactly at the intercept the inverted line is 0 and does not clamp.
        assert estimate_concentration(1.0, 2.0, 1.0) == 0.0

    def test_below_lod_but_above_intercept_still_returns_a_concentration(self) -> None:
        """Pin the behaviour the methodology used to misdescribe.

        Both the manuscript and this function's docstring said "sub-LOD signals
        clamp to zero". They do not: the clamp compares the signal against the
        calibration intercept, and ``estimate_concentration`` never sees the
        LOD. With the demonstration's intercept (0.5) and LOD SNR (3.0), a
        signal of 1.0 is far below the limit of detection yet yields a positive
        concentration. If anyone ever makes the clamp LOD-aware, this fails and
        the prose must be revisited with it.
        """
        signal = 1.0
        slope = demo.FORENSIC_SCENARIO["calibration_slope"]
        intercept = demo.FORENSIC_SCENARIO["calibration_intercept"]
        assert signal < DEFAULT_LOD_SNR, "premise: the signal is below the limit of detection"
        assert signal > intercept, "premise: the signal is above the calibration intercept"
        assert estimate_concentration(signal, slope, intercept) == pytest.approx(0.25)
        # ... and the detector, which does know the LOD, calls it unlikely.
        assert detection_confidence(signal, DEFAULT_LOD_SNR) < 0.5

    def test_nonpositive_slope_raises(self) -> None:
        with pytest.raises(ValueError):
            estimate_concentration(9.0, 0.0, 1.0)


class TestRecoveredDose:
    def test_value(self) -> None:
        assert recovered_dose(4.0, 0.5, 0.1) == pytest.approx(0.2)

    def test_negative_concentration_raises(self) -> None:
        with pytest.raises(ValueError):
            recovered_dose(-1.0, 1.0, 0.1)

    def test_zero_volume_raises(self) -> None:
        with pytest.raises(ValueError):
            recovered_dose(1.0, 0.0, 0.1)

    def test_high_transfer_raises(self) -> None:
        with pytest.raises(ValueError):
            recovered_dose(1.0, 1.0, 1.5)


class TestCosineSimilarity:
    def test_identical(self) -> None:
        assert cosine_similarity((1.0, 2.0, 3.0), (1.0, 2.0, 3.0)) == pytest.approx(1.0)

    def test_orthogonal(self) -> None:
        assert cosine_similarity((1.0, 0.0), (0.0, 1.0)) == pytest.approx(0.0)

    def test_length_mismatch_raises(self) -> None:
        with pytest.raises(ValueError):
            cosine_similarity((1.0, 2.0), (1.0,))

    def test_empty_raises(self) -> None:
        with pytest.raises(ValueError):
            cosine_similarity((), ())

    def test_zero_vector_raises(self) -> None:
        with pytest.raises(ValueError):
            cosine_similarity((0.0, 0.0), (1.0, 1.0))

    def test_large_finite_vectors_do_not_overflow_the_norm(self) -> None:
        """Squaring ``1e200`` directly overflows the norm to ``inf`` and
        returns ``nan``; the scaled evaluation must preserve the cosine."""
        assert cosine_similarity((1e200, 1e200), (1e200, 1e200)) == pytest.approx(1.0)
        assert cosine_similarity((1e200, 0.0), (0.0, 1e200)) == pytest.approx(0.0)
        assert cosine_similarity((1e200, 0.0), (-1e200, 0.0)) == pytest.approx(-1.0)


class TestMatchUnknown:
    def test_top_match(self) -> None:
        ranks = match_unknown((1.0, 0.2, 0.1, 0.05, 0.02))
        assert ranks[0][0] == "ricin"
        assert ranks[0][1] == pytest.approx(1.0)

    def test_empty_library_empty_result(self) -> None:
        assert match_unknown((1.0, 0.0), library={}) == ()

    def test_ranked_descending(self) -> None:
        ranks = match_unknown((0.98, 0.25, 0.12, 0.06, 0.03))
        sims = [sim for _, sim in ranks]
        assert sims == sorted(sims, reverse=True)

    def test_known_library_respected(self) -> None:
        custom = {"a": (1.0, 0.0)}
        assert match_unknown((1.0, 0.0), library=custom)[0][0] == "a"

    def test_heterogeneous_length_library_raises_all_or_nothing(self) -> None:
        """Matching is all-or-nothing: a library containing any
        length-incompatible spectrum raises rather than ranking the compatible
        subset. With one compatible (2-bin) entry and one incompatible
        (4-bin), no partial ranking may be returned.
        """
        mixed = {"compatible": (1.0, 0.0), "four_bin": (1.0, 0.0, 0.0, 0.0)}
        with pytest.raises(ValueError):
            match_unknown((1.0, 0.0), library=mixed)


class TestDecomposeMixture:
    def test_synthesized_60_40_blend_recovers_the_pair(self) -> None:
        # FORENSIC_MIXTURE is the 60/40 ricin + atropine blend.
        decomp = decompose_mixture(demo.FORENSIC_MIXTURE)
        weights = dict(decomp)
        assert len(decomp) == 2
        assert weights["ricin"] == pytest.approx(0.6, abs=1e-3)
        assert weights["atropine"] == pytest.approx(0.4, abs=1e-3)

    def test_pure_single_poison_is_reported_as_one(self) -> None:
        assert decompose_mixture(SPECTRUM_LIBRARY["ricin"]) == (("ricin", 1.0),)

    def test_empty_library_empty_result(self) -> None:
        assert decompose_mixture((1.0, 0.0), library={}) == ()

    def test_zero_vector_raises(self) -> None:
        with pytest.raises(ValueError):
            decompose_mixture((0.0, 0.0))

    def test_empty_unknown_raises(self) -> None:
        with pytest.raises(ValueError):
            decompose_mixture(())

    def test_heterogeneous_length_library_raises(self) -> None:
        with pytest.raises(ValueError):
            decompose_mixture((1.0, 0.0), library={"a": (1.0, 0.0), "b": (1.0, 0.0, 0.0)})

    def test_exercises_the_negative_weight_clip_branch(self) -> None:
        # Unconstrained two-var fit wants a negative weight on b; the fit must
        # clip it and fall back to the positive single component.
        custom = {"a": (1.0, 2.0), "b": (2.0, 1.0)}
        decomp = decompose_mixture((1.0, 3.0), library=custom)
        assert dict(decomp) == {"a": pytest.approx(1.0)}
        assert all(w >= 0 for _, w in decomp)

    def test_exercises_the_collinear_branch(self) -> None:
        custom = {"a": (1.0, 0.5), "b": (2.0, 1.0)}  # b == 2*a
        decomp = decompose_mixture((3.0, 1.5), library=custom)
        assert all(w >= 0 for _, w in decomp)
        assert sum(w for _, w in decomp) == pytest.approx(1.0)

    def test_unexplainable_spectrum_yields_no_fit(self) -> None:
        """A spectrum orthogonal to every library entry has zero weight on
        every candidate; the decomposition reports no components rather than
        forcing a meaningless blend."""
        decomp = decompose_mixture((0.0, 1.0), library={"a": (1.0, 0.0)})
        assert decomp == ()
        with pytest.raises(ValueError):
            decompose_mixture((1.0, 0.0), library={"a": (1.0,), "b": (1.0, 1.0)})


class TestMixtureAnalysis:
    def test_report_shape_on_the_demo_blend(self) -> None:
        report = mixture_analysis(demo.FORENSIC_MIXTURE)
        assert report["num_components"] == 2
        assert report["primary"] == "ricin"
        assert report["secondary"] == "atropine"
        assert isinstance(report["residual"], float)
        assert report["primary_weight"] == pytest.approx(0.6, abs=1e-3)
        assert report["secondary_weight"] == pytest.approx(0.4, abs=1e-3)

    def test_single_component_has_no_secondary(self) -> None:
        report = mixture_analysis(SPECTRUM_LIBRARY["ricin"])
        assert report["num_components"] == 1
        assert report["secondary"] is None

    def test_mismatched_length_library_raises_all_or_nothing(self) -> None:
        with pytest.raises(ValueError):
            mixture_analysis((1.0, 0.0), library={"a": (1.0,)})

    def test_empty_library_returns_empty_report(self) -> None:
        assert mixture_analysis((1.0, 0.0), library={}) == {
            "components": {},
            "primary": "",
            "primary_weight": 0.0,
            "secondary": None,
            "secondary_weight": None,
            "residual": 0.0,
            "num_components": 0,
        }

    def test_shared_validation_messages(self) -> None:
        cases = (
            (((), None), "unknown_spectrum must be non-empty"),
            (((0.0, 0.0), None), "unknown_spectrum must not be the zero vector"),
            (
                ((1.0, 0.0), {"a": (1.0,)}),
                "unknown_spectrum length must match every library spectrum",
            ),
        )
        for (spectrum, library), message in cases:
            with pytest.raises(ValueError, match=message):
                decompose_mixture(spectrum, library=library)
            with pytest.raises(ValueError, match=message):
                mixture_analysis(spectrum, library=library)


class TestVesperTraceReport:
    def test_full_report(self) -> None:
        report = vesper_trace_report(
            signal=9.0,
            noise_rms=1.0,
            volume_ml=0.5,
            transfer_fraction=0.1,
            calibration_slope=2.0,
            calibration_intercept=0.5,
        )
        assert report["snr"] == pytest.approx(9.0)
        assert "recovered_dose" in report
        assert "top_match" not in report

    def test_with_spectrum(self) -> None:
        report = vesper_trace_report(
            signal=9.0,
            noise_rms=1.0,
            volume_ml=0.5,
            transfer_fraction=0.1,
            calibration_slope=2.0,
            calibration_intercept=0.5,
            unknown_spectrum=(1.0, 0.2, 0.1, 0.05, 0.02),
        )
        assert report["top_match"] == "ricin"

    def test_with_mixture(self) -> None:
        report = vesper_trace_report(
            signal=9.0,
            noise_rms=1.0,
            volume_ml=0.5,
            transfer_fraction=0.1,
            calibration_slope=2.0,
            calibration_intercept=0.5,
            mixture_spectrum=demo.FORENSIC_MIXTURE,
        )
        assert report["mixture"]["primary"] == "ricin"
        assert report["mixture"]["num_components"] == 2
