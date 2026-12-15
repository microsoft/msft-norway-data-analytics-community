# Shared base for every demo's codespace. The configurations that catalog/build.mjs
# generates build from this file, so change the base image here.
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# The image's Yarn apt source no longer passes signature checks, which makes every
# apt-get update fail, including those in dev container features. No demo installs
# Yarn from apt, so drop the source.
RUN rm -f /etc/apt/sources.list.d/yarn.list
