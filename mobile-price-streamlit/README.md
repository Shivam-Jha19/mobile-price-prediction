# Mobile Price Prediction (Streamlit)

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Pages: Home dashboard, Price Prediction, Comparison, Insights, About (sidebar).
- `core.py` – data loading, model prediction, buy links, assistant logic
- `train_model.py` – retrains the model into `models/` (auto-runs on first start if missing)
- `data/raw/` – your supplied datasets · `assets/reference_design.jpg` – reference image

Notes: model CV R² ≈ 0.57 (trained on the cleaned CSV; the xlsx prices have no relationship with specs, so it only drives brand stats). Buy links are store *search* links filtered to the predicted price band.
