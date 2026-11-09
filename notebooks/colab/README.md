# Standalone Colab notebooks

Run notebooks in numbered order. They do not import `src/` or clone the repository. Raw dataset is read-only. Prepared files, checkpoints, metrics and logs go to `MyDrive/Otoscope_ConvNeXt_Experiments`.

1. `00_setup_and_audit.ipynb`: runtime, path, classes and image audit.
2. `01_preprocessing_and_split.ipynb`: MD5/near-duplicate grouping and grouped 70/15/15 split.
3. `02_data_augmentation.ipynb`: visualize online train-only transforms.
4. `03_train.ipynb`: train A/B/C from scratch. Set `EPOCHS=1` for smoke test.
5. `04_evaluate.ipynb`: set `RUN_ID` from training; evaluate held-out test.
6. `05_compare_runs.ipynb`: aggregate evaluated runs.

Default data path: `/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset`. Edit `RAW_DATA` in each notebook if extension mount differs. Notebooks do not call `drive.mount`.

`pretrained=False`; augmentation runs only on train; validation/test transforms deterministic. Grouping reduces near-duplicate leakage, but does not guarantee patient separation without patient IDs. Each training execution writes a timestamped run folder with config, history, best/last checkpoints. Evaluation adds metrics and predictions. Do not run preprocessing during training: it recreates only `prepared`.
