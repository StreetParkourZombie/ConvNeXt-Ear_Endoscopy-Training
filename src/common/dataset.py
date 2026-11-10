"""Dataset: ImageFolder theo split đã chuẩn bị ({DATA_ROOT}/{train,val,test}/<class>/).

DATA_ROOT lấy từ env OTOSCOPE_DATA_ROOT, mặc định data/processed_kaggle/images.
Đặt về data/processed/images để chạy lại nhánh Figshare.
"""
from __future__ import annotations

import os

from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder

from .transforms import train_transforms, eval_transforms

DATA_ROOT = os.environ.get("OTOSCOPE_DATA_ROOT", "data/processed_kaggle/images")

CLASSES = [
    "Acute Otitis Media",
    "Cerumen Impaction",
    "Chronic Otitis Media",
    "Myringosclerosis",
    "Normal"
]


def make_loaders(batch_size: int = 16, num_workers: int = 2, img_size: int = 224,
                 pin_memory: bool = False, root=None):
    data_root = root or DATA_ROOT
    train_ds = ImageFolder(f"{data_root}/train", transform=train_transforms(img_size))
    val_ds = ImageFolder(f"{data_root}/val", transform=eval_transforms(img_size))
    test_ds = ImageFolder(f"{data_root}/test", transform=eval_transforms(img_size))
    pin = pin_memory
    loaders = {
        "train": DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                            num_workers=num_workers, pin_memory=pin, drop_last=False),
        "val": DataLoader(val_ds, batch_size=batch_size, shuffle=False,
                          num_workers=num_workers, pin_memory=pin),
        "test": DataLoader(test_ds, batch_size=batch_size, shuffle=False,
                           num_workers=num_workers, pin_memory=pin),
    }
    return loaders, train_ds.classes
