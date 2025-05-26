Settings for property transaction
### TRANSACTIBILITY OF A PARCEL/PROPERTY

Defines the params required for a parcel to be considered transactable;

For instance, for transfer:
- active
- valid
- Enumerated
- In survey
- Valid in land admin
- Boundary is fixed

...etc
#### File structure
/transaction_configs 
- contains the general configurations for each process/transaction
- Each process has a file starting with c_* eg c_transfer.py for transfer
- __init__.py calls requires the process name as defined in file path to bring up the configurations for the specific process
- 

