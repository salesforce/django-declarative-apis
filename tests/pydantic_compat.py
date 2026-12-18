#
# Copyright (c) 2026, salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
"""Helpers that let the test suite run on both pydantic 1.x and 2.x.

pydantic 2 deprecates the pydantic 1 method names, and pydantic 1 lacks the
pydantic 2 replacements, so each helper picks the API of the installed version.
"""

import unittest

import pydantic

PYDANTIC_V2 = int(pydantic.VERSION.split(".")[0]) >= 2

skip_unless_pydantic_v2 = unittest.skipUnless(
    PYDANTIC_V2, "PydanticDeprecationWarning only exists in pydantic 2"
)


def model_dump_json(model):
    if PYDANTIC_V2:
        return model.model_dump_json()
    return model.json()


def model_validate(model_class, data):
    if PYDANTIC_V2:
        return model_class.model_validate(data)
    return model_class.parse_obj(data)


def model_config_value(model_class, name):
    if PYDANTIC_V2:
        return model_class.model_config[name]
    return getattr(model_class.__config__, name)
