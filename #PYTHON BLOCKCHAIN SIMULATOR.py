#PYTHON BLOCKCHAIN SIMULATOR 
# Phase 4: Full chain with mining, validation, and ledger

import hashlib
import datetime

# CONFIGURATION

# Difficulty Controls how hard mining is
# 4 leading zeros = hundreds of attempts per block
# Increase this number to make mining visibly harder

DIFFICULTY = 4
TARGET = "0" * DIFFICULTY

# STARTING WALLET BALANCES

# These are genesis balances - coins that exist at chain start
# In a real blockchain these would come from the genesis block itself
# Every balance after this is calculated purely from transaction history]

balances = {
    "Alice"     : 100,
    "Bob"       : 50,
    "Charlie"   : 30,
    "Diana"     : 20
}


# TRANSACTION VALIDATOR

# Takes a list of raw transaction and a balances dictionary
# Returns two lists: approved and rejected
# Updates the balances dictionary in place as transactions are approved

def validate_transactions(transactions, balances):

    approved = []
    rejected = []

    for tx in transactions:
        tx_id = tx["id"]
        sender = tx["sender"]
        receiver = tx["receiver"]
        amount = tx["amount"]

        sender_balance = balances.get(sender, 0)

        # Rule 1: amount must be positive
        if amount <= 0:
            tx["status"] = "REJECTED - invalid amount"
            rejected.append(tx)

        # Rule 2: cannot send to yourself
        elif sender == receiver:
            tx["status"] = "REJECTED - same sender and receiver"
            rejected.append(tx)
        
        # Rule 3: Sender must have sufficient funds
        elif sender_balance < amount:
            shortfall = amount - sender_balance
            tx["status"] = f"REJECTED - insufficient funds (short {shortfall})"
            rejected.append(tx)

        # All rules passed
        else:
            tx["status"] = "APPROVED"
            approved.append(tx)

            # Update balances immediately so the next transaction
            # in this batch sees the correct updated balance
            balances[sender] -= amount
            balances[receiver] = balances.get(receiver, 0) + amount

        return approved, rejected
    

    # BLOCK MINER

    # Takes a candidate block dictionary and a difficulty integer
    # Runs the proof of work loop until a valid hash is found
    # Returns the block with nonce and hash added
    