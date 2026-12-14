# AI305 Project: Saudi Used Cars

## Files
- `notebooks/01_eda.ipynb` data exploration (Task 1)
- `notebooks/02_regression.ipynb` price prediction (Task 2)
- `notebooks/03_classification.ipynb` Options and Gear_Type (Task 3)
- `src/common.py` loading, cleaning and preprocessing
- `app.py`, `Dockerfile` deployment (Task 4)

## Data
Download `turkibintalib/saudi-arabia-used-cars-dataset` from Kaggle and put
`UsedCarsSA_Unclean_EN.csv` in `data/`.

## Train
    pip install -r requirements-dev.txt
    cd notebooks
    jupyter nbconvert --to notebook --execute --inplace *.ipynb

## Run the API in Docker
    docker build -t car-api .
    docker run -d -p 8000:8000 --name car-api car-api
    python test_api.py
    docker logs car-api

Open `http://localhost:8000/` for the local web interface. The API health check is
available at `http://localhost:8000/api/health`.
