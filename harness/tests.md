# M0.5 verification

- B1 compares the ledger, library checkpoint and README with the approved hybrid sequence. M4 ends application work until the external library is accepted. M5 integrates it.
- B2 uses AIDD 0.9.0 with Python 3.11 or newer. Run the workflow module with the absolute repository path and the onboard preview and validate-contracts subcommands. Expect no missing files or conflicts and a valid contract. Parse both agent profiles as TOML. Profile presence alone does not prove delegation.
- B3 uses the [deterministic suite](../README.md#local-test-setup). Wait for PostgreSQL availability and a non-red Elasticsearch cluster before testing. Use disposable services only. Where ports conflict, match the temporary Compose host port to a temporary copy of the test settings and leave tracked settings unchanged.

On the 35473db application tree, Python 3.9.6, PostgreSQL 10 on loopback port 55432 and Elasticsearch 5.6.16 on 9200, the first run had 50 connection errors during search startup. After green cluster health, all 65 tests passed in 26.785 seconds without application changes. Legacy Selenium remains deferred to M2. No UI or backend behavior changed.
