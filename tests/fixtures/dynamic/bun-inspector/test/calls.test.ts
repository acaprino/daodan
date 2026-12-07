import { expect, test } from "bun:test";
import { target as first } from "../src/first";
import { target as second } from "../src/second";

test("dispatches to the selected function", () => {
  const branch = process.env.DAODAN_BUN_PROBE_TARGET;
  const selected = branch === "first" ? first : second;
  debugger;
  const value = selected();
  expect(value).toBe(branch);
});
