"""Dataset: ImageFolder theo split đã chuẩn bị (data/processed/images/{train,val,test}/<class>/)."""
from __future__ import annotations

from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder

from .transforms import train_transforms, eval_transforms

DATA_ROOT = "data/processed/images"


def make_loaders(batch_size: int = 16, num_workers: int = 2, img_size: int = 224,
                pin_memory: bool = False):
    train_ds = ImageFolder(f"{DATA_ROOT}/train", transform=train_transforms(img_size))
    val_ds = ImageFolder(f"{DATA_ROOT}/val", transform=eval_transforms(img_size))
    test_ds = ImageFolder(f"{DATA_ROOT}/test", transform=eval_transforms(img_size))
    pin = pin_memory
    loaders = {
        "train": DataLoader(train_ds, batch_size=batch_size, shuffle=True,
                            num_workers=num_workers, pin_memory=pin, drop_last=True),
        "val": DataLoader(val_ds, batch_size=batch_size, shuffle=False,
                          num_workers=num_workers, pin_memory=pin),
        "test": DataLoader(test_ds, batch_size=batch_size, shuffle=False,
                           num_workers=num_workers, pin_memory=pin),
    }
    return loaders, train_ds.classes
