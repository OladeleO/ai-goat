FROM jupyter/scipy-notebook:python-3.11

USER root
RUN pip install --no-cache-dir \
    mlflow==2.11.3 \
    scikit-learn==1.4.2 \
    pandas==2.2.2 \
    requests==2.31.0 \
    httpx==0.27.0

USER jovyan
WORKDIR /home/jovyan/work
EXPOSE 8888
