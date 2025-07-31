#!/usr/bin/python
import datetime
import os
import time
from pathlib import Path

import urllib3

import hexoskinclient.client
import hexoskinclient.errors

urllib3.disable_warnings()


def basic_login():
    """basic example to perform login"""
    # You may create a .hxauth file with name=value pairs, one per line, which
    # will populate the auth config.
    if not Path(".hxauth").exists():
        with Path.open(".hxauth", "w") as f:
            str1 = (
                "api_key = your_key\n"
                "api_secret = your_secret\n"
                "auth = user@example.com:passwd\n"
                "base_url = https://api.hexoskin.com\n"
            )
            f.write(str1)

    try:
        with Path.open(".hxauth") as f:
            conf = dict(map(str.strip, line.split("=", 1)) for line in f if line and not line.startswith("#"))
    except Exception:
        raise OSError("Unable to parse .hxauth file!  Please verify that the syntax is correct.") from None

    if conf["api_key"] == "your_key":
        raise ValueError('Please fill the file: ".hxauth" with credentials')

    try:
        # try an oauth2 login
        auth = conf.pop("auth")
        username, password = auth.split(":")
        api = hexoskinclient.client.HexoApi(**conf)
        api.oauth2_get_access_token(username, password)
    except hexoskinclient.errors.HttpBadRequestError:
        # HexoAuth login
        api = hexoskinclient.client.HexoApi(auth=auth, **conf)
    return api


api = basic_login()


def download_raw(format="edf", **kwargs):  # noqa: A002
    """
    An example of downloading raw data and saving it to disk.
    Args:
        format (): "edf"  or "zip"
        **kwargs (): The arguments to determine the data.  Expected to be record=12345 or
        range=12345 for sane filenames.
    """
    formats = {
        "edf": "application/x-edf",
        "zip": "application/octet-stream",
        "csv": "text/csv",
    }
    fmt = format.lower()
    mimetype = formats[fmt]
    fname0 = "_".join(f"{k}_{v}" for k, v in kwargs.items())
    fname = f"{fname0}.{fmt}"
    if fmt == "csv":
        data = api.data.list(kwargs, mimetype)
        with Path.open(fname, "w") as f:
            for line in data:
                f.write(",".join(line) + "\n")
    else:
        with Path.open(fname, "wb") as f:
            f.write(api.data.list(kwargs, mimetype))
        if fmt == "zip":
            import zipfile
            if 'astro' in api.base_url:
                with zipfile.ZipFile(fname, "r") as zip_ref:
                    zip_ref.extractall("./astro")
                os.remove(fname)
            elif '0.0.0.0' in api.base_url:
                with zipfile.ZipFile(fname, "r") as zip_ref:
                    zip_ref.extractall("./docker")
                os.remove(fname)
            else:
                with zipfile.ZipFile(fname, "r") as zip_ref:
                    zip_ref.extractall("./zip")
                os.remove(fname)
    print(f"File written as {fname}")


recs = api.record.list()
for rec in recs:
    download_raw(format="zip", record=rec.id)
ss=32