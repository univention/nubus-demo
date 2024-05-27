# Nubus Demo

Fill some data into a Nubus installation for demonstration purposes.

## Run

### Prepare

First, run the script `01_fetch-demo-data.sh` to grab the necessary files from the
UCS repository (list of usernames and profile photos):

```bash
./01_fetch-demo-data.sh
```

This will create place the user data and profile pictures in the `data/` subdirectory.

### Run with Docker

Run the importer:
It needs the UDM-REST-API Python client, therefore running is easiest with the
accompanying Docker image using `docker-compose`:
```bash
docker compose run --rm import --user cn=admin --pass $PASSWORD https://$NUBUS_HOSTNAME/univention/udm
```
- Replace `$NUBUS_HOSTNAME` with the hostname of your Nubus instance.
- Replace `$PASSWORD` with the LDAP password. \
  You could retrieve the password e.g. like this:
  ```bash
  kubectl get secret nubus-ldap-server-credentials --template='{{.data.adminPassword}}' | base64 -d
  ```

## Lint

After the first checkout, install the dependencies:
```bash
poetry install
```

Run the linter/formatter:
```bash
poetry run ruff format .
```
