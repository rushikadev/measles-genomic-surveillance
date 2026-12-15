FROM mambaorg/micromamba:latest

COPY --chown=$MAMBA_USER:$MAMBA_USER environment.yml /tmp/environment.yml
RUN micromamba install -y -n base -f /tmp/environment.yml && micromamba clean --all --yes

ARG MAMBA_DOCKERFILE_ACTIVATE=1
WORKDIR /app
COPY --chown=$MAMBA_USER:$MAMBA_USER . /app

# Default: run the unit tests. For the workflow: docker run -e NCBI_EMAIL=... <image> snakemake -c4
CMD ["pytest", "-q", "-p", "no:cacheprovider"]
