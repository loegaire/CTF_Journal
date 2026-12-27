# Case closure protocol

Submit four exact answers from the **same accepted investigation chain**:

| Part | Review board question | Answer field |
|---|---|---|
| 1 | Which export run was durably committed by the verified operator? | run_id |
| 2 | Which relay acknowledgement confirms the accepted write of the finalized receipt? | ack_id |
| 3 | What archive key is recovered from the committed document reconstruction? | archive_key |
| 4 | Which closure identifier has both independent reviewers accepting the exact sealed register? | closure_id |

Preserve the case, prefixes and hyphens in the original values. Join the answers with one
underscore between each pair, without whitespace, a hash, or any other transformation.

Format: BYPASS_CTF{RUN-XXXXXXXXXX_ACK-XXXXXXXXXX_AK-XXXXXXXXXX_CL-XXXXXXXXXX}
Each X-placeholder represents the corresponding original identifier.

The review board requires the authentic chain: rejected, withdrawn, incomplete and
unrelated cases cannot contribute any answers. All four values must be associated with
one case that satisfies the closure requirements.
