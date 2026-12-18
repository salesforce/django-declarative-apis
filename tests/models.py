#
# Copyright (c) 2019, salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
from typing import Optional

import pydantic
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation
from django.contrib.contenttypes.models import ContentType
from django.db import models


class TestModel(models.Model):
    int_field = models.IntegerField()

    EXPANDABLE_DICT_RETURN = {"key": "value"}
    EXPANDABLE_STRING_RETURN = "string"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def mutate_action(self):
        self.int_field += 1
        self.save()

    @property
    def expandable_dict(self):
        return TestModel.EXPANDABLE_DICT_RETURN

    @property
    def expandable_string(self):
        return TestModel.EXPANDABLE_STRING_RETURN


class ChildModel(models.Model):
    id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    test = models.ForeignKey(TestModel, on_delete=models.CASCADE)
    parent = models.ForeignKey(
        "ParentModel", related_name="children", on_delete=models.CASCADE
    )


class ParentModel(models.Model):
    nonstandard_id = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100)
    favorite = models.ForeignKey(ChildModel, null=True, on_delete=models.CASCADE)
    root = models.ForeignKey(
        "RootNode", related_name="parents", null=True, on_delete=models.CASCADE
    )


class RootNode(models.Model):
    id = models.IntegerField(primary_key=True)
    parent_field = models.ForeignKey(ParentModel, on_delete=models.CASCADE)


class InefficientLeaf(models.Model):
    id = models.IntegerField(primary_key=True)


class InefficientBranchA(models.Model):
    id = models.IntegerField(primary_key=True)
    leaf = models.ForeignKey(InefficientLeaf, on_delete=models.CASCADE)


class InefficientBranchB(models.Model):
    id = models.IntegerField(primary_key=True)
    leaf = models.ForeignKey(InefficientLeaf, on_delete=models.CASCADE)


class InefficientRoot(models.Model):
    id = models.IntegerField(primary_key=True)
    branch_a = models.ForeignKey(InefficientBranchA, on_delete=models.CASCADE)
    branch_b = models.ForeignKey(InefficientBranchB, on_delete=models.CASCADE)


class TaggableItem(models.Model):
    """A generic-relation child, pointed at by a `GenericForeignKey`."""

    name = models.CharField(max_length=100)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")


class TaggedOwnerA(models.Model):
    """An owner exposing a to-many `GenericRelation` (``items``)."""

    name = models.CharField(max_length=100)
    items = GenericRelation(TaggableItem)


class TaggedOwnerB(models.Model):
    """A second, distinct owner of the same `GenericRelation` collection."""

    name = models.CharField(max_length=100)
    items = GenericRelation(TaggableItem)


class M2MTarget(models.Model):
    name = models.CharField(max_length=100)


class M2MOwner(models.Model):
    """An owner exposing a to-many `ManyToManyField` (``targets``)."""

    name = models.CharField(max_length=100)
    targets = models.ManyToManyField(M2MTarget)


class PydanticBranch(pydantic.BaseModel):
    id: Optional[int] = None


class PydanticBranchChildClass(PydanticBranch):
    pass


# The class keyword form of the config works on both pydantic 1.x and 2.x;
# pydantic 1 ignores `model_config`.
class InefficientPydanticRoot(pydantic.BaseModel, arbitrary_types_allowed=True):
    id: Optional[int] = None
    branch_a: Optional[InefficientBranchA] = None
    branch_b: Optional[InefficientBranchB] = None
    branch_p: Optional[PydanticBranch] = None


try:
    import dirtyfields

    class DirtyFieldsModel(dirtyfields.DirtyFieldsMixin, models.Model):
        field = models.CharField(max_length=100)
        fk_field = models.ForeignKey(TestModel, null=False, on_delete=models.CASCADE)

except Exception:
    pass
