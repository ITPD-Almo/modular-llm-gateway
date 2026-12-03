# Browser console

Use the browser console to try a plugin order, test a new policy, and investigate a request by its ID. It starts the released v0.7.0 gateway in local Docker containers with the fake provider and synthetic input.

## Start the console

Have Python 3.12 and Docker available. Run these commands from the repository root. Load the reviewed image once if `docker image inspect llmgw:0.7.0` reports it is missing.

```sh
curl -fsSLo load-container-image.sh \
  https://github.com/ITPD-Almo/modular-llm-gateway/releases/download/v0.7.0/load-container-image.sh
sh load-container-image.sh
```

Start the console and open the loopback address printed in the terminal.

```sh
python3 -B -m tools.customer_console.serve --port 8788
```

Use Ctrl+C to stop the console and its containers. The console requires a local Docker socket. Its history and active and previous preview revisions are scoped to one console session.

## Test one of your plugins

In **Plugins**, copy the displayed folder path. Use reviewed standalone Python files with one class implementing the [two hooks](plugins.md#the-hook-contract). Name files in the order you want them to run, for example `10_mask_order.py` and `20_edit_reply.py`. The folder accepts up to eight `.py` files of at most 64 KiB each. The console sets up the metadata and uppercase plugins around the folder plugins.

To try the supplied example from the repository root while the console is running, copy the file into the default folder.

```sh
cp -i tools/customer_console/demo-plugins/10_mask_order.py \
  tools/customer_console/drop-in-plugins/
```

1. Click **Add order-mask example** to fill a test that expects `[ORDER HIDDEN]` in the reply and requires `ORDER-4096` to be absent. For your own plugin, enter your synthetic input and the expected result.
2. Click **Run plugin tests**. Each result shows what the running candidate returned, the expectation, and the request ID. You can run up to five tests with up to 500 characters per field.
3. If all tests pass, click **Review activation**. The preview shows the active and candidate configurations, the ordered chains, added, removed or updated files, source diffs for updates, and the checks that will rerun. Confirm with **Activate tested revision**.
4. To restore the preceding revision, click **Review rollback** and check the same information before confirming. The console restores the earlier tested snapshot, including its Python source, and reruns the saved tests before switching.

Use **Exact reply** when you know the complete output, including `fake:` and the space that follows when the provider reply reaches the browser as-is. Text comparisons are case-sensitive. **Reply includes or omits text** can test a mask and the absence of the original identifier in one request. **Named request hook stops the chat** expects HTTP 500 and a matching request-stage plugin exception from the named candidate class.

Activation requires a passing test of the exact folder contents. If you edit files after testing, run the tests again. The candidate runs with Docker networking disabled, with its files mounted read-only and with no provider key. The console keeps only request metadata and hook events in its request history. Custom expected results are kept in memory to repeat the checks during the session.

## Three-minute support-ticket demo

| Step | Show | Say |
| --- | --- | --- |
| 1 | On v1, click **Run sample**. | “The fake provider echoes what it received. The ticket ID is masked and the order ID is visible.” |
| 2 | Test v2, open **Review activation**, then confirm and run the sample. | “All three checks passed. The preview shows the added order-mask plugin. The same request now masks both IDs.” |
| 3 | Test **Broken candidate**. | “The gateway returned HTTP 200, but the reply exposed the ticket ID. The expected-result check caught it.” |
| 4 | Open **Review rollback**, confirm, and run the sample. | “The rollback preview shows the order mask coming out. After the switch, the ticket stays masked and the order ID is visible again.” |

The Playground can also compare two policies on the same input and open a request's hook timeline. The timeout drill shows a 504 for one request and a healthy gateway that serves the next request.
