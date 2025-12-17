# Known Issue: Non-Deterministic Set Iteration (RESOLVED)

This repository contains the fixed implementation. The previous bug stemmed from returning sets and iterating over them to build output strings and hashes. The fix converts sets to sorted lists before output and report generation, removing the process-dependent flakiness.

Status: Fixed (see README for details)
