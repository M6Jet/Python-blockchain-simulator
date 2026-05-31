#PYTHON BLOCKCHAIN SIMULATOR 

import hashlib
import datetime


# Difficulty Controls how hard mining is


DIFFICULTY = 4
TARGET = "0" * DIFFICULTY

# STARTING WALLET BALANCES



balances = {
    "Alice"     : 100,
    "Bob"       : 50,
    "Charlie"   : 30,
    "Diana"     : 20
}


# TRANSACTION VALIDATOR



def validate_transactions(transactions, balances):

    approved = []
    rejected = []

    for tx in transactions:
        tx_id = tx["id"]
        sender = tx["sender"]
        receiver = tx["receiver"]
        amount = tx["amount"]

        sender_balance = balances.get(sender, 0)

        
        if amount <= 0:
            tx["status"] = "REJECTED - invalid amount"
            rejected.append(tx)

        
        elif sender == receiver:
            tx["status"] = "REJECTED - same sender and receiver"
            rejected.append(tx)
        
        
        elif sender_balance < amount:
            shortfall = amount - sender_balance
            tx["status"] = f"REJECTED - insufficient funds (short {shortfall})"
            rejected.append(tx)

        
        else:
            tx["status"] = "APPROVED"
            approved.append(tx)

            
            balances[sender] -= amount
            balances[receiver] = balances.get(receiver, 0) + amount

    return approved, rejected
    

# BLOCK MINER


    

def mine_block(candidate, difficulty):
    target = "0" * difficulty
    nonce = 0
    attempts = 0

    print(f"\n Mining Block {candidate['index']}", end="")

    while True:

        
        candidate["nonce"] = nonce

            
        block_string = str(candidate).encode()
        hash_attempt = hashlib.sha256(block_string).hexdigest()
        attempts += 1

        
        if hash_attempt[0:difficulty] == target:
            candidate["hash"] = hash_attempt
            print(f" Mined in {attempts} attempts (nonce: {nonce})")
            return candidate
            
        
        nonce += 1

        
        if attempts % 200 == 0:
            print(".", end="", flush=True)



# CHAIN VALIDATOR



def validate_chain(blockchain, difficulty):

    target = "0" * difficulty
    chain_valid = True
    issues_found = []

    for i in range(1, len(blockchain)):

        current = blockchain[i]
        previous = blockchain[i - 1]
        
        
        block_copy = {
            "index"     : current["index"],
            "timestamp" : current["timestamp"],
            "transactions": current["transactions"],
            "previous_hash": current["previous_hash"],
            "nonce"     : current.get("nonce", 0)
        }

        recalculated = hashlib.sha256(str(block_copy).encode()).hexdigest()

        # Check 1: hash integrity
        if current["hash"] != recalculated:
            issues_found.append(f"Block {current['index']}: hash mismatch — data tampered")
            chain_valid = False

        # Check 2: chain link
        if current["previous_hash"] != previous["hash"]:
            issues_found.append(f"Block {current['index']}: broken chain link")
            chain_valid = False

        # Check 3: proof of work
        if current["hash"][0:difficulty] != target:
            issues_found.append(f"Block {current['index']}: proof of work invalid")
            chain_valid = False

    return chain_valid, issues_found


# GENESIS BLOCK


genesis = {
    "index"     : 0,
    "timestamp" : str(datetime.datetime.now()),
    "transactions": [],
    "previous_hash": "0",
    "nonce"         : 0
}

genesis["hash"] = hashlib.sha256(str(genesis).encode()).hexdigest()

blockchain = [genesis]

print("=" * 52)
print(" PYTHON BLOCKCHAIN SIMULATOR - FULL RUN")
print("=" * 52)
print(f"\nGenesis block created")
print(f"Hash: {genesis['hash'][:24]}...")

# BATCH 1 - TRANSACTIONS FOR BLOCK 1

print("\n--- Processing Transaction Batch 1 ---")

batch_1 = [
    {"id": 1, "sender": "Alice",    "receiver": "Bob",      "amount": 30},
    {"id": 2, "sender": "Bob",      "receiver": "Charlie",  "amount": 20},
    {"id": 3, "sender": "Charlie",   "receiver": "Diana",    "amount": 999}, # will fail
    {"id": 4, "sender": "Diana",     "receiver": "Alice",    "amount": 10},
    {"id": 5, "sender": "Alice",    "receiver": "Alice",    "amount": 5}, # will fail
]

approved_1, rejected_1 = validate_transactions(batch_1, balances)

print(f"Submitted : {len(batch_1)} transactions")
print(f"Approved : {len(approved_1)}")
print(f"Rejected : {len(rejected_1)}")

for tx in rejected_1:
    print(f" x TX#{tx['id']} - {tx['status']}")

block_1_candidate = {
    "index"         : 1,
    "timestamp"     : str(datetime.datetime.now()),
    "transactions"  : approved_1,
    "previous_hash" : genesis["hash"]
}

block_1 = mine_block(block_1_candidate, DIFFICULTY)
blockchain.append(block_1)

# BATCH 2 - TRANSACTIONS FOR BLOCK 2

print("\n--- Processing Transaction Batch 2 ---")

batch_2 = [
    {"id": 6, "sender": "Bob",      "receiver": "Alice",    "amount": 0}, # will fail
    {"id": 7, "sender": "Alice",     "receiver": "Charlie",   "amount": 25},
    {"id": 8, "sender": "Charlie",   "receiver": "Bob",       "amount": 15},
    {"id": 9, "sender": "Diana",    "receiver": "Charlie",   "amount": 8},
    {"id": 10, "sender": "Bob",     "receiver": "Diana",     "amount": 5},

]

approved_2, rejected_2 = validate_transactions(batch_2, balances)

print(f"Submitted : {len(batch_2)} transactions")
print(f"Approved  : {len(approved_2)}")
print(f"Rejected  : {len(rejected_2)}")

for tx in rejected_2:
    print(f" x TX#{tx['id']} - {tx['status']}")

block_2_candidate = {
    "index"     : 2,
    "timestamp" : str(datetime.datetime.now()),
    "transactions": approved_2,
    "previous_hash": block_1["hash"]
}

block_2 = mine_block(block_2_candidate, DIFFICULTY)
blockchain.append(block_2)

# BATCH 3 - TRANSACTIONS FOR BLOCK 3

print("\n--- Processing Transactions Batch 3 ---")

batch_3 = [
    {"id": 11, "sender": "Charlie", "receiver": "Alice",    "amount": 10},
    {"id": 12, "sender": "Alice",   "receiver": "Diana",    "amount": 20},
    {"id": 13, "sender": "Diana", "receiver": "Bob",        "amount": 500}, # will fail
    {"id": 14, "sender": "Bob",   "receiver": "Charlie",    "amount": 12},
    {"id": 15, "sender": "Alice", "receiver": "Bob",        "amount": 8 }, 
]

approved_3, rejected_3 = validate_transactions(batch_3, balances)

print(f"Submitted :{len(batch_3)} transactions")
print(f"Approved  :{len(approved_3)}")
print(f"Rejected  : {len(rejected_3)}")

for tx in rejected_3:
    print(f" x TX#{tx['id']} - {tx['status']}")

block_3_candidate = {
    "index"     : 3,
    "timestamp" : str(datetime.datetime.now()),
    "transactions" : approved_3,
    "previous_hash" : block_1["hash"]
}

block_3 = mine_block(block_3_candidate, DIFFICULTY)
blockchain.append(block_3)

#   CHAIN VALIDATION - FULL REPORT

print(f"\n\n{'=' * 52}")
print(" CHAIN VALIDATION REPORT")
print(f"{'=' * 52}")

is_valid, issues = validate_chain(blockchain, DIFFICULTY)

print(f"\nTotal blocks: {len(blockchain)}")
print(f"Difficulty    : {DIFFICULTY} (target: '{TARGET})")

if is_valid:
    print(f"Chain status: FULLY VALID")
else:
    print(f"Chain status: COMPROMISED")
    print(f"\nISSUES found:")
    for issue in issues:
        print(f" x {issue}")


# FULL BLOCKCHAIN REPORT

print(f"\n{'=' * 52}")
print(" FULL BLOCKCHAIN LEDGER")
print(f"{'=' * 52}")

for block in blockchain:

    print(f"\n {'-' * 52}")
    print(f" BLOCK {block['index']}")
    print(f"{'-' * 52}")
    print(f" Timestamp : {block['timestamp']}")
    print(f" Nonce     : {block.get('nonce', 'N/A')}")
    print(f" Preb Hash : {block['previous_hash'][:24]}")
    print(f" This Hash : {block['hash'][:24]}...")

    if len(block["transactions"]) == 0:
        print(f"    Transcations: None (genesis block)")
    else:
        print(f"    Transactions: {len(block['transactions'])}")
        for tx in block["transactions"]:
            print(f"    TX#{tx['id']:02d} | {tx['sender']:<10} → {tx['receiver']:<10} | {tx['amount']:>4} coins")

#   WALLET LEDGER

print(f"\n{'=' * 52}")
print(" WALLET BALANCE LEDGER")
print(f" (calculated from full transaction history)")
print(f" {'=' * 52}")

ledger = {
    "Alice" : 100,
    "Bob"   : 50,
    "Charlie": 30,
    "Diana" : 20
}

for block in blockchain:
    if block["index"] == 0:
        continue        # continue skips the rest of this loop iteration

    for tx in block["transactions"]:
        sender  = tx["sender"]
        receiver = tx["receiver"]
        amount = tx["amount"]

        ledger[sender]  -= amount
        ledger[receiver] + ledger.get(receiver, 0) + amount

print()
total_coins = 0

for wallet, balances in ledger.items():
    bar = " " * (balances // 5)
    print(f"{wallet:<10} : {balances:>4} coins {bar}")
    total_coins += balances

print(f"\n{'-' * 52}")
print(f" Total coins in circulation: {total_coins}")
print(f" (should equal genesis total: {100 + 50 + 30 + 20})")
print(f"{'=' * 52}")