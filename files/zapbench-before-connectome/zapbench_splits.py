# Copyright 2026 The Google Research Authors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Split constants and index functions of ZAPBench, copied verbatim.

Source: https://github.com/google-research/zapbench at commit
7347b3b21a3f332e281b774c945f1505dd966abf, files zapbench/constants.py and zapbench/data_utils.py
(Apache License 2.0, header above). Changes from the original: only the selection (nine constants,
three functions) and the wrapper class `constants` that keeps the original spelling
`constants.NAME` inside the functions. test_q031.py compares this file with the installed
`zapbench` package when it is available.
"""


class constants:  # pylint: disable=invalid-name
  CONDITION_OFFSETS = (0, 649, 2422, 3078, 3735, 5047, 5638, 6623, 7279, 7879)
  CONDITION_PADDING = 1
  CONDITIONS_TRAIN = (0, 1, 2, 4, 5, 6, 7, 8)
  CONDITIONS_HOLDOUT = (3,)
  CONDITIONS = CONDITIONS_TRAIN + CONDITIONS_HOLDOUT
  CONDITION_NAMES = ('gain', 'dots', 'flash', 'taxis', 'turning', 'position',
                     'open loop', 'rotation', 'dark')
  VAL_FRACTION = 0.1
  TEST_FRACTION = 0.2
  MAX_CONTEXT_LENGTH = 256
  PREDICTION_WINDOW_LENGTH = 32


def get_condition_bounds(condition: int) -> tuple[int, int]:
  """Get bounds of a condition's temporal indices while accounting for padding.

  Args:
    condition: Condition number, starting from zero.

  Returns:
    (inclusive_min, exclusive_max)-tuple of boundaries.
  """
  if condition < 0 or condition >= len(constants.CONDITION_OFFSETS) - 1:
    raise ValueError(
        f'condition must be in [0, {len(constants.CONDITION_OFFSETS)-1}]'
    )
  return (
      constants.CONDITION_OFFSETS[condition] + constants.CONDITION_PADDING,
      constants.CONDITION_OFFSETS[condition + 1] - constants.CONDITION_PADDING,
  )


def adjust_condition_bounds_for_split(
    split: str,
    inclusive_min: int,
    exclusive_max: int,
    num_timesteps_context: int,
) -> tuple[int, int]:
  """Adjust condition bounds for a split.

  Args:
    split: Requested split, 'train' (training set), 'val' (validation set),
      'test' (test set), 'test_holdout' (test set for a condition that was
      held-out from training), 'train_val' (train and validation set), or
      None (in which case the condition is not split).
    inclusive_min: Lower bound.
    exclusive_max: Upper bound.
    num_timesteps_context: Number of timesteps for context.

  Returns:
    (inclusive_min, exclusive_max)-tuple of boundaries.
  """
  num_timesteps_total = exclusive_max - inclusive_min
  num_timesteps_test = int(num_timesteps_total * constants.TEST_FRACTION)
  num_timesteps_val = int(num_timesteps_total * constants.VAL_FRACTION)
  num_timesteps_train = (
      num_timesteps_total - num_timesteps_test - num_timesteps_val
  )

  if split == 'train':
    exclusive_max = inclusive_min + num_timesteps_train
  elif split == 'val':
    exclusive_max = inclusive_min + num_timesteps_train + num_timesteps_val
    inclusive_min += num_timesteps_train - num_timesteps_context
  elif split == 'train_val':
    exclusive_max = inclusive_min + num_timesteps_train + num_timesteps_val
  elif split == 'test':
    inclusive_min += (
        num_timesteps_train + num_timesteps_val - num_timesteps_context
    )
  elif split == 'test_holdout':
    inclusive_min += constants.MAX_CONTEXT_LENGTH - num_timesteps_context
  elif split is None:
    pass
  else:
    raise ValueError(
        f'split must be train, val, test, test_holdout or None but is {split}.'
    )

  assert (
      inclusive_min >= 0
  ), f'inclusive_min must be >= 0 but is {inclusive_min}.'
  assert inclusive_min < exclusive_max, 'inclusive_min must be < exclusive_max.'

  return inclusive_min, exclusive_max


def get_num_windows(
    inclusive_min: int, exclusive_max: int, num_timesteps_context: int
) -> int:
  """Given condition bounds, calculate number of prediction windows at stride 1."""
  return (
      exclusive_max
      - inclusive_min
      - constants.PREDICTION_WINDOW_LENGTH
      - num_timesteps_context
      + 1
  )
