"""
Install the configcat-client and redis packages before using this sample project

pip install configcat-client redis
"""

import redis
import configcatclient
from configcatclient import ConfigCatOptions
from configcatclient.interfaces import ConfigCache
from configcatclient.user import User

class RedisConfigCatCache(ConfigCache):
    def __init__(self, host: str, port: int, username: str = None, password: str = None, ssl: bool = False):
        self._redis = redis.Redis(
            host=host,
            port=port,
            username=username,
            password=password,
            ssl=ssl,
            decode_responses=True,
            # Timeout for the initial TCP handshake
            socket_connect_timeout=5,
            # Timeout for the established TCP connection
            socket_timeout=5,
        )

    def get(self, key):
        return self._redis.get(key)

    def set(self, key, value):
        self._redis.set(key, value)

    def close(self):
        self._redis.close()

if __name__ == '__main__':
    redis_cache = RedisConfigCatCache(
        # Replace the below with your own connection settings
        host="localhost",
        port=6379,
        username="default",
        password="myRedisPassword123"
    )
    # Initialize the ConfigCatClient with your ConfigCat SDK Key.
    configcat_client = configcatclient.get('YOUR-CONFIGCAT-SDK-KEY', ConfigCatOptions(config_cache=redis_cache))

    # Create a user object to identify your user (optional).
    user_object = User('Some UserID', email='configcat@example.com', custom={'version': '1.0.0'})

    feature_flag_value = configcat_client.get_value(
        'myBooleanSetting', False, user_object)

    print("'myBooleanSetting' value from ConfigCat: " + str(feature_flag_value))

    configcat_client.close()

    # Close the connection to the Redis cache
    redis_cache.close()
