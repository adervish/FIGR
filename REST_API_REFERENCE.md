# Provenance Blockchain - Complete REST API Reference

**Base URL:** `https://api.provenance.io`

**Swagger UI:** https://api.provenance.io/swagger/

**Total Endpoints:** 224+

---

## API Categories

Provenance blockchain exposes REST APIs for both:
1. **Provenance-specific modules** (custom financial services features)
2. **Cosmos SDK standard modules** (inherited from Cosmos SDK)

---

## 🏦 Provenance-Specific Modules

### Attribute Module (`/provenance/attribute/v1/`)
Manage blockchain attributes for accounts

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/attribute/v1/accountdata/{account}` | GET | Get account data attribute value |
| `/provenance/attribute/v1/accounts/{attribute_name}` | GET | Query accounts with a given attribute |
| `/provenance/attribute/v1/attribute/{account}/scan/{suffix}` | GET | Scan attributes matching suffix |
| `/provenance/attribute/v1/attribute/{account}/{name}` | GET | Get specific attribute |
| `/provenance/attribute/v1/attributes/{account}` | GET | Get all attributes for account |
| `/provenance/attribute/v1/params` | GET | Get attribute module parameters |

### Marker Module (`/provenance/marker/v1/`) ⭐
**Manage tokenized assets and markers - KEY FOR LOAN TRACKING**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/marker/v1/all` | GET | **List all markers** |
| `/provenance/marker/v1/detail/{id}` | GET | **Get marker details (includes NAV!)** |
| `/provenance/marker/v1/netassetvalues/{id}` | GET | **Get net asset values for marker** |
| `/provenance/marker/v1/accesscontrol/{id}` | GET | Get marker access control |
| `/provenance/marker/v1/accountdata/{denom}` | GET | Get marker account data |
| `/provenance/marker/v1/escrow/{id}` | GET | Get marker escrow |
| `/provenance/marker/v1/getdenommetadata/{denom}` | GET | Get denomination metadata |
| `/provenance/marker/v1/holding/{id}` | GET | **Get who holds this marker** |
| `/provenance/marker/v1/supply/{id}` | GET | Get marker supply |
| `/provenance/marker/v1/params` | GET | Get marker module parameters |

### Metadata Module (`/provenance/metadata/v1/`) ⭐
**Manage scopes, sessions, and records - KEY FOR LOAN NFTs**

#### Scope Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/metadata/v1/scopes/all` | GET | **List all scopes** |
| `/provenance/metadata/v1/scope/{scope_id}` | GET | **Get specific scope (loan NFT)** |
| `/provenance/metadata/v1/scope/{scope_id}/records` | GET | Get all records in scope |
| `/provenance/metadata/v1/scope/{scope_id}/sessions` | GET | Get all sessions in scope |
| `/provenance/metadata/v1/scope/{scope_id}/record/{name}` | GET | Get specific record |
| `/provenance/metadata/v1/scope/{scope_id}/session/{session_id}` | GET | Get specific session |
| `/provenance/metadata/v1/scope/{scope_id}/session/{session_id}/records` | GET | Get session records |
| `/provenance/metadata/v1/scope/{scope_id}/session/{session_id}/record/{name}` | GET | Get specific session record |
| `/provenance/metadata/v1/scope/{scope_id}/record/{record_name}/session` | GET | Get session for record |

#### Record Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/metadata/v1/records/all` | GET | List all records |
| `/provenance/metadata/v1/record/{record_addr}` | GET | Get specific record |
| `/provenance/metadata/v1/record/{record_addr}/scope` | GET | Get scope for record |
| `/provenance/metadata/v1/record/{record_addr}/session` | GET | Get session for record |

#### Session Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/metadata/v1/sessions/all` | GET | List all sessions |
| `/provenance/metadata/v1/session/{session_id}` | GET | Get specific session |
| `/provenance/metadata/v1/session/{session_id}/records` | GET | Get session records |
| `/provenance/metadata/v1/session/{session_id}/record/{name}` | GET | Get specific session record |
| `/provenance/metadata/v1/session/{session_addr}/scope` | GET | Get scope for session |

#### Specification Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/metadata/v1/contractspecs/all` | GET | List all contract specs |
| `/provenance/metadata/v1/contractspec/{specification_id}` | GET | Get contract specification |
| `/provenance/metadata/v1/contractspec/{specification_id}/recordspecs` | GET | Get record specs for contract |
| `/provenance/metadata/v1/contractspec/{specification_id}/recordspec/{name}` | GET | Get specific record spec |
| `/provenance/metadata/v1/scopespecs/all` | GET | List all scope specs |
| `/provenance/metadata/v1/scopespec/{specification_id}` | GET | Get scope specification |
| `/provenance/metadata/v1/recordspecs/all` | GET | List all record specs |
| `/provenance/metadata/v1/recordspec/{specification_id}` | GET | Get record specification |

#### Other Metadata Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/metadata/v1/netassetvalues/{id}` | GET | **Get NAV for metadata** |
| `/provenance/metadata/v1/ownership/{address}` | GET | Get ownership info |
| `/provenance/metadata/v1/valueownership/{address}` | GET | Get value ownership |
| `/provenance/metadata/v1/accountdata/{metadata_addr}` | GET | Get account data |
| `/provenance/metadata/v1/addr/{addrs}` | GET | Get metadata by addresses |
| `/provenance/metadata/v1/locator/{owner}` | GET | Get object store locator |
| `/provenance/metadata/v1/locator/scope/{scope_id}` | GET | Get locator for scope |
| `/provenance/metadata/v1/locator/uri/{uri}` | GET | Get locator by URI |
| `/provenance/metadata/v1/locators/all` | GET | List all locators |
| `/provenance/metadata/v1/locator/params` | GET | Get locator parameters |
| `/provenance/metadata/v1/params` | GET | Get metadata module parameters |

### Exchange Module (`/provenance/exchange/v1/`)
**On-chain exchange for trading assets**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/exchange/v1/markets` | GET | List all markets |
| `/provenance/exchange/v1/market/{market_id}` | GET | Get market details |
| `/provenance/exchange/v1/market/{market_id}/orders` | GET | Get orders in market |
| `/provenance/exchange/v1/market/{market_id}/order/{external_id}` | GET | Get specific order |
| `/provenance/exchange/v1/market/{market_id}/commitments` | GET | Get market commitments |
| `/provenance/exchange/v1/market/{market_id}/commitment/{account}` | GET | Get account commitment |
| `/provenance/exchange/v1/market/{market_id}/validate` | GET | Validate market |
| `/provenance/exchange/v1/orders` | GET | List all orders |
| `/provenance/exchange/v1/order/{order_id}` | GET | Get specific order |
| `/provenance/exchange/v1/orders/market/{market_id}` | GET | Get orders by market |
| `/provenance/exchange/v1/orders/market/{market_id}/{external_id}` | GET | Get order by external ID |
| `/provenance/exchange/v1/orders/owner/{owner}` | GET | Get orders by owner |
| `/provenance/exchange/v1/orders/asset/{asset}` | GET | Get orders by asset |
| `/provenance/exchange/v1/commitments` | GET | List all commitments |
| `/provenance/exchange/v1/commitments/account/{account}` | GET | Get account commitments |
| `/provenance/exchange/v1/commitments/market/{market_id}` | GET | Get market commitments |
| `/provenance/exchange/v1/payments` | GET | List all payments |
| `/provenance/exchange/v1/payment/{source}` | GET | Get payments by source |
| `/provenance/exchange/v1/payment/{source}/{external_id}` | GET | Get payment by external ID |
| `/provenance/exchange/v1/payments/source/{source}` | GET | Get payments by source |
| `/provenance/exchange/v1/payments/target/{target}` | GET | Get payments by target |
| `/provenance/exchange/v1/fees/order` | GET | Get order fees |
| `/provenance/exchange/v1/fees/payment` | GET | Get payment fees |
| `/provenance/exchange/v1/fees/commitment_settlement` | GET | Get commitment settlement fees |
| `/provenance/exchange/v1/validate/create_market` | GET | Validate create market |
| `/provenance/exchange/v1/validate/manage_fees` | GET | Validate manage fees |
| `/provenance/exchange/v1/validate/market/{market_id}` | GET | Validate market |
| `/provenance/exchange/v1/params` | GET | Get exchange parameters |

### Name Module (`/provenance/name/v1/`)
**Manage blockchain name records**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/name/v1/resolve/{name}` | GET | Resolve name to address |
| `/provenance/name/v1/lookup/{address}` | GET | Lookup names for address |
| `/provenance/name/v1/params` | GET | Get name module parameters |

### MsgFees Module (`/provenance/msgfees/v1/`)
**Query message-based fees**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/msgfees/v1/all` | GET | List all message fees |
| `/provenance/msgfees/v1/params` | GET | Get msgfees parameters |
| `/provenance/tx/v1/calculate_msg_based_fee` | GET | Calculate message fee |

### Hold Module (`/provenance/hold/v1/`)
**Query held funds**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/hold/v1/funds` | GET | Get all held funds |
| `/provenance/hold/v1/funds/{address}` | GET | Get held funds for address |

### Oracle Module (`/provenance/oracle/v1/`)
**Query oracle data**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/oracle/v1/oracle` | GET | Get oracle info |
| `/provenance/oracle/v1/oracle_address` | GET | Get oracle address |

### Trigger Module (`/provenance/trigger/v1/`)
**Query blockchain triggers**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/trigger/v1/triggers` | GET | List all triggers |
| `/provenance/trigger/v1/triggers/{id}` | GET | Get specific trigger |

### IBC Rate Limit (`/provenance/ibcratelimit/v1/`)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/ibcratelimit/v1/params` | GET | Get IBC rate limit parameters |

### IBC Hooks (`/provenance/ibchooks/v1/`)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/provenance/ibchooks/v1/params` | GET | Get IBC hooks parameters |

---

## 🌐 Cosmos SDK Standard Modules

### Bank Module (`/cosmos/bank/v1beta1/`) ⭐
**Query account balances and token supplies**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/bank/v1beta1/balances/{address}` | GET | **Get all balances for address** |
| `/cosmos/bank/v1beta1/balances/{address}/by_denom` | GET | Get balance by denomination |
| `/cosmos/bank/v1beta1/spendable_balances/{address}` | GET | Get spendable balances |
| `/cosmos/bank/v1beta1/spendable_balances/{address}/by_denom` | GET | Get spendable balance by denom |
| `/cosmos/bank/v1beta1/supply` | GET | **Get total token supply** |
| `/cosmos/bank/v1beta1/supply/by_denom` | GET | Get supply by denomination |
| `/cosmos/bank/v1beta1/denoms_metadata` | GET | List all denom metadata |
| `/cosmos/bank/v1beta1/denoms_metadata/{denom}` | GET | Get metadata for denom |
| `/cosmos/bank/v1beta1/denoms_metadata_by_query_string` | GET | Query denom metadata |
| `/cosmos/bank/v1beta1/denom_owners/{denom}` | GET | Get owners of denomination |
| `/cosmos/bank/v1beta1/denom_owners_by_query` | GET | Query denom owners |
| `/cosmos/bank/v1beta1/send_enabled` | GET | Check if send is enabled |
| `/cosmos/bank/v1beta1/params` | GET | Get bank module parameters |

### Transaction Module (`/cosmos/tx/v1beta1/`) ⭐
**Query and decode transactions**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/tx/v1beta1/txs` | GET | **Query transactions by events** |
| `/cosmos/tx/v1beta1/txs/block/{height}` | GET | **Get transactions in block** |
| `/cosmos/tx/v1beta1/txs/{hash}` | GET | Get transaction by hash |
| `/cosmos/tx/v1beta1/decode` | POST | Decode transaction |
| `/cosmos/tx/v1beta1/decode/amino` | POST | Decode amino transaction |
| `/cosmos/tx/v1beta1/encode` | POST | Encode transaction |
| `/cosmos/tx/v1beta1/encode/amino` | POST | Encode amino transaction |
| `/cosmos/tx/v1beta1/simulate` | POST | Simulate transaction |

### Tendermint Module (`/cosmos/base/tendermint/v1beta1/`) ⭐
**Query blocks and node information**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/base/tendermint/v1beta1/blocks/latest` | GET | **Get latest block (with timestamp!)** |
| `/cosmos/base/tendermint/v1beta1/blocks/{height}` | GET | **Get block by height (with timestamp!)** |
| `/cosmos/base/tendermint/v1beta1/node_info` | GET | Get node information |
| `/cosmos/base/tendermint/v1beta1/syncing` | GET | Check if node is syncing |
| `/cosmos/base/tendermint/v1beta1/validatorsets/latest` | GET | Get latest validator set |
| `/cosmos/base/tendermint/v1beta1/validatorsets/{height}` | GET | Get validator set at height |
| `/cosmos/base/tendermint/v1beta1/abci_query` | GET | ABCI query |

### Node Module (`/cosmos/base/node/v1beta1/`)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/base/node/v1beta1/config` | GET | Get node configuration |
| `/cosmos/base/node/v1beta1/status` | GET | Get node status |

### Auth Module (`/cosmos/auth/v1beta1/`)
**Query accounts and authentication**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/auth/v1beta1/accounts` | GET | List all accounts |
| `/cosmos/auth/v1beta1/accounts/{address}` | GET | Get account information |
| `/cosmos/auth/v1beta1/account_info/{address}` | GET | Get detailed account info |
| `/cosmos/auth/v1beta1/address_by_id/{id}` | GET | Get address by account ID |
| `/cosmos/auth/v1beta1/module_accounts` | GET | List module accounts |
| `/cosmos/auth/v1beta1/module_accounts/{name}` | GET | Get specific module account |
| `/cosmos/auth/v1beta1/bech32` | GET | Get bech32 prefix |
| `/cosmos/auth/v1beta1/bech32/{address_bytes}` | GET | Convert address bytes to bech32 |
| `/cosmos/auth/v1beta1/bech32/{address_string}` | GET | Convert bech32 to address bytes |
| `/cosmos/auth/v1beta1/params` | GET | Get auth module parameters |

### Staking Module (`/cosmos/staking/v1beta1/`)
**Query validators and delegations**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/staking/v1beta1/validators` | GET | List all validators |
| `/cosmos/staking/v1beta1/validators/{validator_addr}` | GET | Get validator information |
| `/cosmos/staking/v1beta1/validators/{validator_addr}/delegations` | GET | Get validator delegations |
| `/cosmos/staking/v1beta1/validators/{validator_addr}/delegations/{delegator_addr}` | GET | Get specific delegation |
| `/cosmos/staking/v1beta1/validators/{validator_addr}/unbonding_delegations` | GET | Get unbonding delegations |
| `/cosmos/staking/v1beta1/validators/{validator_addr}/delegations/{delegator_addr}/unbonding_delegation` | GET | Get specific unbonding |
| `/cosmos/staking/v1beta1/delegations/{delegator_addr}` | GET | Get all delegations for delegator |
| `/cosmos/staking/v1beta1/delegators/{delegator_addr}/validators` | GET | Get delegator's validators |
| `/cosmos/staking/v1beta1/delegators/{delegator_addr}/validators/{validator_addr}` | GET | Get specific validator for delegator |
| `/cosmos/staking/v1beta1/delegators/{delegator_addr}/redelegations` | GET | Get redelegations |
| `/cosmos/staking/v1beta1/delegators/{delegator_addr}/unbonding_delegations` | GET | Get unbonding delegations |
| `/cosmos/staking/v1beta1/historical_info/{height}` | GET | Get historical staking info |
| `/cosmos/staking/v1beta1/pool` | GET | Get staking pool |
| `/cosmos/staking/v1beta1/params` | GET | Get staking parameters |

### Distribution Module (`/cosmos/distribution/v1beta1/`)
**Query rewards and commissions**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/distribution/v1beta1/delegators/{delegator_address}/rewards` | GET | Get all rewards for delegator |
| `/cosmos/distribution/v1beta1/delegators/{delegator_address}/rewards/{validator_address}` | GET | Get rewards from validator |
| `/cosmos/distribution/v1beta1/delegators/{delegator_address}/validators` | GET | Get delegator's validators |
| `/cosmos/distribution/v1beta1/delegators/{delegator_address}/withdraw_address` | GET | Get withdraw address |
| `/cosmos/distribution/v1beta1/validators/{validator_address}` | GET | Get validator distribution info |
| `/cosmos/distribution/v1beta1/validators/{validator_address}/commission` | GET | Get validator commission |
| `/cosmos/distribution/v1beta1/validators/{validator_address}/outstanding_rewards` | GET | Get outstanding rewards |
| `/cosmos/distribution/v1beta1/validators/{validator_address}/slashes` | GET | Get validator slashes |
| `/cosmos/distribution/v1beta1/community_pool` | GET | Get community pool |
| `/cosmos/distribution/v1beta1/params` | GET | Get distribution parameters |

### Governance Module (`/cosmos/gov/v1beta1/` and `/cosmos/gov/v1/`)
**Query proposals and votes**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/gov/v1/proposals` | GET | List all proposals |
| `/cosmos/gov/v1/proposals/{proposal_id}` | GET | Get specific proposal |
| `/cosmos/gov/v1/proposals/{proposal_id}/deposits` | GET | Get proposal deposits |
| `/cosmos/gov/v1/proposals/{proposal_id}/deposits/{depositor}` | GET | Get specific deposit |
| `/cosmos/gov/v1/proposals/{proposal_id}/votes` | GET | Get proposal votes |
| `/cosmos/gov/v1/proposals/{proposal_id}/votes/{voter}` | GET | Get specific vote |
| `/cosmos/gov/v1/proposals/{proposal_id}/tally` | GET | Get proposal tally |
| `/cosmos/gov/v1/constitution` | GET | Get chain constitution |
| `/cosmos/gov/v1/params/{params_type}` | GET | Get governance parameters |

### Slashing Module (`/cosmos/slashing/v1beta1/`)
**Query validator slashing information**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/slashing/v1beta1/signing_infos` | GET | List all signing info |
| `/cosmos/slashing/v1beta1/signing_infos/{cons_address}` | GET | Get signing info for validator |
| `/cosmos/slashing/v1beta1/params` | GET | Get slashing parameters |

### Mint Module (`/cosmos/mint/v1beta1/`)
**Query inflation and minting**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/mint/v1beta1/inflation` | GET | Get current inflation rate |
| `/cosmos/mint/v1beta1/annual_provisions` | GET | Get annual provisions |
| `/cosmos/mint/v1beta1/params` | GET | Get mint module parameters |

### Evidence Module (`/cosmos/evidence/v1beta1/`)
**Query evidence of misbehavior**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/evidence/v1beta1/evidence` | GET | List all evidence |
| `/cosmos/evidence/v1beta1/evidence/{hash}` | GET | Get specific evidence |

### Upgrade Module (`/cosmos/upgrade/v1beta1/`)
**Query chain upgrades**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/upgrade/v1beta1/current_plan` | GET | Get current upgrade plan |
| `/cosmos/upgrade/v1beta1/applied_plan/{name}` | GET | Get applied upgrade plan |
| `/cosmos/upgrade/v1beta1/upgraded_consensus_state/{last_height}` | GET | Get upgraded consensus state |
| `/cosmos/upgrade/v1beta1/module_versions` | GET | Get module versions |
| `/cosmos/upgrade/v1beta1/authority` | GET | Get upgrade authority |

### AuthZ Module (`/cosmos/authz/v1beta1/`)
**Query authorizations**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/authz/v1beta1/grants` | GET | Query all grants |
| `/cosmos/authz/v1beta1/grants/grantee/{grantee}` | GET | Get grants by grantee |
| `/cosmos/authz/v1beta1/grants/granter/{granter}` | GET | Get grants by granter |

### FeeGrant Module (`/cosmos/feegrant/v1beta1/`)
**Query fee allowances**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/feegrant/v1beta1/allowance/{granter}/{grantee}` | GET | Get fee allowance |
| `/cosmos/feegrant/v1beta1/allowances/{grantee}` | GET | Get all allowances for grantee |
| `/cosmos/feegrant/v1beta1/issued/{granter}` | GET | Get allowances issued by granter |

### Group Module (`/cosmos/group/v1/`)
**Query group functionality**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/group/v1/groups` | GET | List all groups |
| `/cosmos/group/v1/group_info/{group_id}` | GET | Get group information |
| `/cosmos/group/v1/group_members/{group_id}` | GET | Get group members |
| `/cosmos/group/v1/groups_by_admin/{admin}` | GET | Get groups by admin |
| `/cosmos/group/v1/groups_by_member/{address}` | GET | Get groups by member |
| `/cosmos/group/v1/group_policy_info/{address}` | GET | Get group policy info |
| `/cosmos/group/v1/group_policies_by_admin/{admin}` | GET | Get policies by admin |
| `/cosmos/group/v1/group_policies_by_group/{group_id}` | GET | Get policies by group |
| `/cosmos/group/v1/proposal/{proposal_id}` | GET | Get group proposal |
| `/cosmos/group/v1/proposals_by_group_policy/{address}` | GET | Get proposals by policy |
| `/cosmos/group/v1/proposals/{proposal_id}/tally` | GET | Get proposal tally |
| `/cosmos/group/v1/vote_by_proposal_voter/{proposal_id}/{voter}` | GET | Get specific vote |
| `/cosmos/group/v1/votes_by_proposal/{proposal_id}` | GET | Get votes for proposal |
| `/cosmos/group/v1/votes_by_voter/{voter}` | GET | Get votes by voter |

### Quarantine Module (`/cosmos/quarantine/v1beta1/`)
**Query quarantined funds**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/quarantine/v1beta1/funds` | GET | Get all quarantined funds |
| `/cosmos/quarantine/v1beta1/funds/{to_address}` | GET | Get quarantined funds for address |
| `/cosmos/quarantine/v1beta1/funds/{to_address}/{from_address}` | GET | Get specific quarantined funds |
| `/cosmos/quarantine/v1beta1/active/{to_address}` | GET | Get active quarantines |
| `/cosmos/quarantine/v1beta1/auto/{to_address}` | GET | Get auto-quarantine status |
| `/cosmos/quarantine/v1beta1/auto/{to_address}/{from_address}` | GET | Get specific auto-quarantine |

### Sanction Module (`/cosmos/sanction/v1beta1/`)
**Query sanctioned addresses**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/sanction/v1beta1/all` | GET | Get all sanctions |
| `/cosmos/sanction/v1beta1/check/{address}` | GET | Check if address is sanctioned |
| `/cosmos/sanction/v1beta1/temp` | GET | Get temporary sanctions |
| `/cosmos/sanction/v1beta1/params` | GET | Get sanction parameters |

### Circuit Module (`/cosmos/circuit/v1/`)
**Query circuit breaker functionality**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/circuit/v1/accounts` | GET | List circuit breaker accounts |
| `/cosmos/circuit/v1/accounts/{address}` | GET | Get circuit breaker account |
| `/cosmos/circuit/v1/disable_list` | GET | Get disabled messages list |

### Consensus Module (`/cosmos/consensus/v1/`)
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cosmos/consensus/v1/params` | GET | Get consensus parameters |

---

## 🔑 Key Endpoints for Your Use Case

### For Tracking Loan Originations & Values:

1. **Marker NAV Query:**
   ```
   GET /provenance/marker/v1/detail/{id}
   GET /provenance/marker/v1/netassetvalues/{id}
   GET /provenance/marker/v1/all
   ```

2. **Metadata (Loan NFTs):**
   ```
   GET /provenance/metadata/v1/scope/{scope_id}
   GET /provenance/metadata/v1/scopes/all
   GET /provenance/metadata/v1/netassetvalues/{id}
   ```

3. **Block Timestamps:**
   ```
   GET /cosmos/base/tendermint/v1beta1/blocks/latest
   GET /cosmos/base/tendermint/v1beta1/blocks/{height}
   ```

4. **Transactions:**
   ```
   GET /cosmos/tx/v1beta1/txs (with events parameter)
   GET /cosmos/tx/v1beta1/txs/block/{height}
   ```

5. **Account Balances:**
   ```
   GET /cosmos/bank/v1beta1/balances/{address}
   ```

---

## 📖 Documentation Links

- **Swagger UI (Interactive):** https://api.provenance.io/swagger/
- **Swagger YAML:** https://api.provenance.io/swagger/swagger.yaml
- **Developer Docs:** https://developer.provenance.io/docs/build/libraries/
- **Cosmos SDK Docs:** https://docs.cosmos.network/

---

## 💡 Quick Examples

### Get All Markers
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100"
```

### Get Marker with NAV
```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM"
```

### Get Latest Block with Timestamp
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/latest"
```

### Get Transactions from Block
```bash
curl "https://api.provenance.io/cosmos/tx/v1beta1/txs/block/BLOCK_HEIGHT"
```

### Get Account Balance
```bash
curl "https://api.provenance.io/cosmos/bank/v1beta1/balances/ADDRESS"
```

---

## 📝 Notes

- **No Authentication Required:** All GET endpoints are public
- **Pagination:** Most list endpoints support pagination parameters
- **Rate Limiting:** Be respectful with API calls
- **Testnet API:** Replace with testnet endpoint for testing

---

**Total: 224+ REST API endpoints available!**
