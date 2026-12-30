# ConfigCat Console Sample Apps

Sample apps demonstrating how to use [ConfigCat feature flags](https://configcat.com) in Python console applications.

## Prerequisites

- A [ConfigCat account](https://app.configcat.com/auth/signup)
- [Python 3](https://www.python.org/downloads/)
- A running [Redis](https://redis.io) server (required only for the Redis cache sample)

## Setup

1. Navigate to the directory containing the samples.

2. Install the [ConfigCat SDK for Python](https://configcat.com/docs/sdk-reference/python/):

    ```bash
    python3 -m pip install configcat-client
    ```

3. In the sample you want to run, replace the SDK Key with your own [ConfigCat SDK Key](https://app.configcat.com/sdkkey) and update the feature flag or setting keys to match those in your [ConfigCat Dashboard](https://app.configcat.com).

## Run the samples

### Targeting rules and percentage rollouts

This sample demonstrates how to evaluate a text setting for different users using targeting rules and percentage options.

```bash
python3 consolesample.py
```

### Basic feature flag

This sample demonstrates how to evaluate a single feature flag for a user.

```bash
python3 consolesample2.py
```

### Redis cache

This sample demonstrates how to use Redis as a custom cache for the ConfigCat client.

1. Install the [Redis Python client](https://pypi.org/project/redis):

   ```bash
   python3 -m pip install redis
   ```

2. Configure your Redis server and update the host, port, username, and password in the sample to match your Redis configuration.

3. Make sure your Redis server is running, then run the sample:

   ```bash
   python3 consolesample-redis-cache.py
   ```
