[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 01 · First run

**Goal** · Inspect the same three lines through both workbench paths. No model, API key or account is needed.

## 1 · Start from a known revision

On Linux, from a new checkout, run these commands in a terminal.

```bash
git clone https://github.com/bartytime4life/Shake-Bake-LLM.git
cd Shake-Bake-LLM
git rev-parse HEAD
./scripts/run-workbench
```

Record the commit. Line links in this manual point to a fixed revision. The launcher selects a supported Python and normally opens `http://127.0.0.1:8421`. Follow the terminal address if you choose another port. Keep the terminal open.

<details>
<summary>Python reports 3.10 or the port is busy</summary>

Run `type -a python3` and `/usr/bin/python3 --version`. A pyenv override can hide a newer system interpreter. Use the launcher before changing a machine-wide default. For a port conflict use `./scripts/run-workbench --port 8422`. The alternate origin can have different browser preferences.

</details>

## 2 · Create a disposable fixture

In another terminal, create a fresh directory. This writes only a synthetic text file. Do not run the file.

```bash
case_dir=$(mktemp -d) &&
printf '%s\n' 'def total(item, qty):' '    return item["price"] * qty' 'total({}, 2)' > "$case_dir/cart.py" &&
printf '%s\n' "$case_dir"
```

Use **Connect folder** with the printed absolute path. Keep Local AI off. In **Prepare source brief**, ask *Where does cart.py read price in total, and what does the caller pass?* Select **Prepare brief**. Inspect the actual captured lines, the original question and any gaps. Expect evidence-only preparation. A missing excerpt is a retrieval issue to investigate before trying a model.

## 3 · Check the location independently

In **Diagnose a failed run**, paste this synthetic input, leave the working directory blank and select **Find failing source**.

```text
Traceback (most recent call last):
  File "cart.py", line 3, in <module>
    total({}, 2)
  File "cart.py", line 2, in total
    return item["price"] * qty
KeyError: 'price'
```

Check that line 2 reads the key and line 3 supplies an empty dictionary. Compare **Copy debugging brief** with the earlier brief. One path starts from locations, the other from a natural-language query. Neither needs to execute the source.

**Exit check** · You should be able to point to the lookup and its caller and explain why the product’s intended behavior for missing prices remains unknown. Stop the service with Ctrl+C. Remove only the disposable fixture when finished.

[Quickstart](../quickstart.md) · [Try the stale-source drill](Failure-Analysis.md)

---

[Contents](Home.md)　 ·　[02 · System architecture](Architecture.md) →
