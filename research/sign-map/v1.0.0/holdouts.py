"""Repeat frozen, observation-scale Task 3 challenges with the Task 7 scorer."""

from core import OUT
import holdout

holdout.OUT = OUT
holdout.molecular()
holdout.fibrils()
