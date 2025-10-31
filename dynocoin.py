from web3 import Web3
import time

# Connect to Ronin RPC
rpc_url = "https://api.roninchain.com/rpc"
web3 = Web3(Web3.HTTPProvider(rpc_url))

# V3 pool contract address (DynoCoin/USDC)
pool_address = web3.to_checksum_address("0x8d896c96ffcafbf12d86dd4510236de7bcfa7dcf")

# Your USDC token address on Ronin
USDC_ADDRESS = web3.to_checksum_address("0x0b7007c13325c48911f73a2dad5fa5dcbf808adc")

# ABI snippet for V3 pool functions: slot0, token0, token1
pool_abi = [
    {
        "inputs": [],
        "name": "slot0",
        "outputs": [
            {"internalType": "uint160", "name": "sqrtPriceX96", "type": "uint160"},
            {"internalType": "int24",   "name": "tick",          "type": "int24"},
            {"internalType": "uint16",  "name": "observationIndex", "type": "uint16"},
            {"internalType": "uint16",  "name": "observationCardinality", "type": "uint16"},
            {"internalType": "uint16",  "name": "observationCardinalityNext", "type": "uint16"},
            {"internalType": "uint8",   "name": "feeProtocol",         "type": "uint8"},
            {"internalType": "uint8",   "name": "unlocked",            "type": "uint8"}  # Changed from bool
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "token0",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "token1",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    }
]

# Instantiate contract
pool = web3.eth.contract(address=pool_address, abi=pool_abi)

# Token decimals
TOKEN0_DECIMALS = 6   # USDC decimals
TOKEN1_DECIMALS = 18  # DynoCoin decimals

# Fetch token0 and token1 addresses once (no need to repeat every loop)
token0 = pool.functions.token0().call()
token1 = pool.functions.token1().call()

try:
    while True:
        try:
            # Call slot0 to get sqrtPriceX96
            slot0 = pool.functions.slot0().call()
            sqrtPriceX96 = slot0[0]

            # Compute price
            price_raw = (sqrtPriceX96 / (2 ** 96)) ** 2

            # Adjust price for decimals difference
            adjusted_price = price_raw * (10 ** (TOKEN0_DECIMALS - TOKEN1_DECIMALS))

            # Calculate USD price per DynoCoin (invert if USDC is token0)
            if token0.lower() == USDC_ADDRESS.lower():
                price_usd = 1 / adjusted_price
            else:
                price_usd = adjusted_price

            print(f"DynoCoin price in USD: ${price_usd:.6f}")

        except Exception as e:
            print(f"Error fetching price: {e}")

        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopped by user")
