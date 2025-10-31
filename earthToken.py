from web3 import Web3
import time

# Connect to Ronin RPC
rpc_url = "https://api.roninchain.com/rpc"
web3 = Web3(Web3.HTTPProvider(rpc_url))

# Pool addresses
earth_dyno_pool_address = web3.to_checksum_address("0xc356cd52364541379ad4d31a889b7031e758220a")
dyno_usdc_pool_address = web3.to_checksum_address("0x8d896c96ffcafbf12d86dd4510236de7bcfa7dcf")  # Dyno/USDC

# Token addresses
earth_address = web3.to_checksum_address("0xC89384CD2970C916DC75DA8E11524EBE6D77FA07")  # Earth
dyno_address = web3.to_checksum_address("0x7DC167E270D5EF683CEAF4AFCDF2EFBDD667A9A7")   # DynoCoin

# ABI snippet
pool_abi = [
    {
        "inputs": [], "name": "slot0",
        "outputs": [{"internalType": "uint160", "name": "sqrtPriceX96", "type": "uint160"},
                    {"internalType": "int24", "name": "tick", "type": "int24"},
                    {"internalType": "uint16", "name": "observationIndex", "type": "uint16"},
                    {"internalType": "uint16", "name": "observationCardinality", "type": "uint16"},
                    {"internalType": "uint16", "name": "observationCardinalityNext", "type": "uint16"},
                    {"internalType": "uint8", "name": "feeProtocol", "type": "uint8"},
                    {"internalType": "uint8", "name": "unlocked", "type": "uint8"}],
        "stateMutability": "view", "type": "function"
    },
    {
        "inputs": [], "name": "token0",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view", "type": "function"
    },
    {
        "inputs": [], "name": "token1",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view", "type": "function"
    }
]

def get_price(pool_address, invert=False, decimals0=18, decimals1=18):
    pool = web3.eth.contract(address=pool_address, abi=pool_abi)
    token0 = pool.functions.token0().call()
    token1 = pool.functions.token1().call()

    slot0 = pool.functions.slot0().call()
    sqrt_price = slot0[0]
    raw_price = (sqrt_price / (2 ** 96)) ** 2
    adjusted_price = raw_price * (10 ** (decimals0 - decimals1))

    return 1 / adjusted_price if invert else adjusted_price

try:
    while True:
        try:
            # Get Earth/Dyno price
            price_earth_in_dyno = get_price(earth_dyno_pool_address, earth_address)

            # Get Dyno/USD price
            price_dyno_in_usd = get_price(dyno_usdc_pool_address, dyno_address, decimals0=6, decimals1=18)  # USDC = 6 decimals

            # Earth/USD = (Earth/Dyno) × (Dyno/USD)
            price_earth_in_usd = price_earth_in_dyno * price_dyno_in_usd

            print(f"Earth price in USD: ${price_earth_in_usd:.10f}")

        except Exception as e:
            print(f"Error fetching price: {e}")

        time.sleep(3)

except KeyboardInterrupt:
    print("\nStopped by user")
