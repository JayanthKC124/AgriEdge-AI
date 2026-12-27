# data/

* `yield_data.csv` - SYNTHETIC crop-yield data (see `tabular/make_dataset.py`). Replace with real data having the columns:
  `crop, N, P, K, pH, rainfall, temperature, humidity, yield_q_per_acre`, then run `python tabular/train_lgbm.py --real`.
* `plantvillage/` - put your leaf images here, one folder per class (created by `vision/prepare_dataset.py`).
  Folder names should look like `Tomato___Early_blight` so the website can show crop + disease and match advice.
