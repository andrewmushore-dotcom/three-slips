import base64
import json
from datetime import datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo
import altair as alt
import streamlit as st
from engine import MIN_SLIP_EDGE, TYPES

ICON = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAABmJLR0QA/wD/AP+gvaeTAAADaUlEQVR4nO2bz2sUZxjHP8/MziLdWlA32HSDBA9aUE+uggjZIkKxFm2hhVIopZfSf8CEVg+B+jMU717roYWK1tJeWvBHWmmzTSBIKMUKVnDXmIwmNWSJ2biPB5MQNdmdaGaedHc+p519n5n5zHd33pl3mFeojhxck90mjrwDtClkgFeBFTXWs2IK8FEGED3vefptZ7HPr7aCLNTwRVN2jyAngC2hqEaBMInytfcg0dF5//d785c8RXt650qP8mlE90ciGQ3DInx2eOjPs083uHMXOlZtXee5lQsIbZHqhU8KeD+XahnpLhXycxtmA2hP71zpuZULwGYTxfARYE8ulRntLhV7Zr50Zj54lE/X8cHPovDVoXT2jZllATjUlH1LkZ9MzaLldlmTG7v8K2MOIArHrI0ipjnpTB5g+jq/HUd6aq9Td4xPTVUyzvRNTiOScj13vwN1d8kLTqXybkJVWhCtWtf23lbSLasXvf2B3/7hWu+/L2AYLiLyegLRtbUKN2Rbad2cWfQO/MLIsg4AWOcs44FNFLzkBCiqa+IArAWsiQOwFrAmDsBawJqGDyARpGjwhg+y4PPTBflveOx5nCJFDjZtqz4QqHMa/hRo+AAC9QG7P9rB2tbFD4eDULw+zMVv8gEqwyFQAK2bXnuu4XAQXNcNUBUeDX8KxAFYC1gTB2AtYE0cgLWANXEA1gLWBLoTvPlXkYnxB6EIFK4PhbLdoMTDYWsBaxo+gEB9wN5PczSvT4dvs4QM3vD58dTlmnWBAmhenw5tOBwaAZ9hNvwpEAdgLWBNHIC1gDVxANYC1sQBACVrCUMmEsAtYEO1qmt9Nxm5cz86rSXAvzUSpKyQUOFv0eoBdH/Xu2RiywmBooNyzlrEDOGSkyyXv2/UfkAr8oPTOdo/Cpy0ljGg/4if73MAyprsAgatjaJExOkA1AHo8q+MqTofTs+8rHsUOXN4qOdn5t4IHfV7LqJ6wNQsEvRqkvFPZpaeeDvh11Lxj1yq5R7wZrVptf9f9CoP5e0v7/bPzid+5vWM7lIhn3s5MwDsmp5xWRcociZJad/cg6far9z5yo7V5RVTx4GPUZKRWIZDv4q2Hx3q/WW+xpp/888z29e4k5UPFPaBbAHSgBeK6oszARQFCgqXUTl/xM/3PZ4wOj+PAPdG4rJqQIdLAAAAAElFTkSuQmCC")
LOGO = """<img class="logo" alt="Three Slips" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNTQuMjc2IDExNCIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSJUaHJlZSBTbGlwcyI+PHBhdGggdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMCA0KSIgZmlsbD0iI2ZmYzlhMyIgZD0iTTAgMC4wSDMwVjguOUE0LjYgNC42IDAgMCAwIDMwIDE4LjFWMjcuMEgwVjE4LjFBNC42IDQuNiAwIDAgMCAwIDguOVpNMCAzMy41SDUwVjQyLjRBNC42IDQuNiAwIDAgMCA1MCA1MS42VjYwLjVIMFY1MS42QTQuNiA0LjYgMCAwIDAgMCA0Mi40Wk0wIDY3LjBIMTAwVjc1LjlBNC42IDQuNiAwIDAgMCAxMDAgODUuMVY5NC4wSDBWODUuMUE0LjYgNC42IDAgMCAwIDAgNzUuOVpNMTMxLjAxIDQwLjc0VjguMDZIMTIxLjA0Vi0wLjA4SDE1MC41MVY4LjA2SDE0MC42MVY0MC43NFpNMTUzLjY1IDQwLjc0Vi0yLjI4SDE2Mi4yNFYxMi41OEgxNjIuNTVRMTYzLjMzIDExLjMxIDE2NC40IDEwLjQ2UTE2NS40NiA5LjYxIDE2Ni44MyA5LjE2UTE2OC4xOSA4LjcxIDE2OS44MSA4LjcxUTE3Mi40NiA4LjcxIDE3NC4xNCA5Ljc0UTE3NS44MSAxMC43OCAxNzYuNjMgMTIuODFRMTc3LjQ0IDE0Ljg0IDE3Ny40NCAxNy45MVY0MC43NEgxNjguODRWMjBRMTY4Ljg0IDE5LjEzIDE2OC42NyAxOC40NlExNjguNTEgMTcuNzkgMTY4LjE2IDE3LjMyUTE2Ny44MSAxNi44NCAxNjcuMjcgMTYuNTlRMTY2LjczIDE2LjM0IDE2NS45OCAxNi4zNFExNjQuNzYgMTYuMzQgMTYzLjkzIDE3LjEyUTE2My4wOSAxNy45IDE2Mi42NiAxOS4yOFExNjIuMjQgMjAuNjcgMTYyLjI0IDIyLjU3VjQwLjc0Wk0xODIuMDQgNDAuNzRWOS40MkgxODkuMjVMMTg5LjggMTMuODNIMTkwLjFRMTkwLjY1IDEyLjI1IDE5MS40NiAxMS4xMVExOTIuMjggOS45NiAxOTMuNCA5LjMzUTE5NC41MiA4LjcgMTk1LjkgOC43UTE5Ni41NiA4LjcgMTk3LjE4IDguODJRMTk3LjggOC45NCAxOTguMjYgOS4xNVYxNy42NUgxOTUuNDRRMTk0LjA5IDE3LjY1IDE5My4xNiAxOC4xNVExOTIuMjQgMTguNjUgMTkxLjY4IDE5LjYzUTE5MS4xMiAyMC42MSAxOTAuODcgMjIuMDlRMTkwLjYzIDIzLjU2IDE5MC42MyAyNS41VjQwLjc0Wk0yMTIuMDYgNDEuNDVRMjA3Ljc0IDQxLjQ1IDIwNC44OCAzOS43OFEyMDIuMDIgMzguMTEgMjAwLjYyIDM0LjQ5UTE5OS4yMiAzMC44OCAxOTkuMjIgMjUuMDlRMTk5LjIyIDE5LjIgMjAwLjcgMTUuNlEyMDIuMTggMTIgMjA1LjA2IDEwLjM1UTIwNy45NCA4LjcxIDIxMi4xNiA4LjcxUTIxNi4zNiA4LjcxIDIxOS4xMSAxMC4yM1EyMjEuODUgMTEuNzUgMjIzLjE5IDE1LjIzUTIyNC41NCAxOC43MiAyMjQuNTQgMjQuNjZWMjYuNjlIMjA4LjAxUTIwOC4wMyAyOS41MyAyMDguNCAzMS4zOFEyMDguNzcgMzMuMjMgMjA5LjY2IDM0LjEzUTIxMC41NSAzNS4wNCAyMTIuMTMgMzUuMDRRMjEzLjEyIDM1LjA0IDIxMy44NCAzNC43MVEyMTQuNTYgMzQuMzkgMjE1LjAyIDMzLjcyUTIxNS40OCAzMy4wNSAyMTUuNzEgMzIuMDJRMjE1Ljk0IDMwLjk4IDIxNS45NiAyOS41N0gyMjQuNDZRMjI0LjQ0IDMyLjU4IDIyMy42NSAzNC44MlEyMjIuODYgMzcuMDYgMjIxLjMgMzguNTJRMjE5Ljc1IDM5Ljk4IDIxNy40MyA0MC43MlEyMTUuMTEgNDEuNDUgMjEyLjA2IDQxLjQ1Wk0yMDguMDQgMjIuMDdIMjE1LjdRMjE1LjcgMjAuMTcgMjE1LjUxIDE4Ljg1UTIxNS4zMiAxNy41MyAyMTQuOTEgMTYuNjlRMjE0LjUgMTUuODYgMjEzLjgxIDE1LjVRMjEzLjEyIDE1LjEzIDIxMi4xMyAxNS4xM1EyMTAuNjcgMTUuMTMgMjA5LjggMTUuODlRMjA4Ljk0IDE2LjY1IDIwOC41NCAxOC4xN1EyMDguMTMgMTkuNjkgMjA4LjA0IDIyLjA3Wk0yNDAuMDkgNDEuNDVRMjM1Ljc3IDQxLjQ1IDIzMi45MSAzOS43OFEyMzAuMDUgMzguMTEgMjI4LjY1IDM0LjQ5UTIyNy4yNSAzMC44OCAyMjcuMjUgMjUuMDlRMjI3LjI1IDE5LjIgMjI4LjczIDE1LjZRMjMwLjIxIDEyIDIzMy4wOSAxMC4zNVEyMzUuOTcgOC43MSAyNDAuMTkgOC43MVEyNDQuMzkgOC43MSAyNDcuMTQgMTAuMjNRMjQ5Ljg4IDExLjc1IDI1MS4yMyAxNS4yM1EyNTIuNTcgMTguNzIgMjUyLjU3IDI0LjY2VjI2LjY5SDIzNi4wNFEyMzYuMDYgMjkuNTMgMjM2LjQzIDMxLjM4UTIzNi44IDMzLjIzIDIzNy42OSAzNC4xM1EyMzguNTggMzUuMDQgMjQwLjE2IDM1LjA0UTI0MS4xNSAzNS4wNCAyNDEuODcgMzQuNzFRMjQyLjU5IDM0LjM5IDI0My4wNSAzMy43MlEyNDMuNTIgMzMuMDUgMjQzLjc0IDMyLjAyUTI0My45NyAzMC45OCAyNDMuOTkgMjkuNTdIMjUyLjQ5UTI1Mi40NyAzMi41OCAyNTEuNjggMzQuODJRMjUwLjg5IDM3LjA2IDI0OS4zMyAzOC41MlEyNDcuNzggMzkuOTggMjQ1LjQ2IDQwLjcyUTI0My4xNCA0MS40NSAyNDAuMDkgNDEuNDVaTTIzNi4wNyAyMi4wN0gyNDMuNzNRMjQzLjczIDIwLjE3IDI0My41NCAxOC44NVEyNDMuMzUgMTcuNTMgMjQyLjk0IDE2LjY5UTI0Mi41MyAxNS44NiAyNDEuODQgMTUuNVEyNDEuMTUgMTUuMTMgMjQwLjE2IDE1LjEzUTIzOC43IDE1LjEzIDIzNy44MyAxNS44OVEyMzYuOTcgMTYuNjUgMjM2LjU3IDE4LjE3UTIzNi4xNiAxOS42OSAyMzYuMDcgMjIuMDdaTTEzNi4zNyA5NC43MVExMzMuMzUgOTQuNzEgMTMwLjczIDk0LjEzUTEyOC4xMSA5My41NSAxMjYuMTIgOTIuMTFRMTI0LjE0IDkwLjY3IDEyMy4wMSA4OC4xOVExMjEuODkgODUuNzEgMTIxLjg5IDgxLjlRMTIxLjg5IDgxLjY5IDEyMS44OSA4MS4zNVExMjEuOSA4MSAxMjEuOTMgODAuNzdIMTMxLjE0UTEzMS4xMyA4MS4wMyAxMzEuMTMgODEuMzNRMTMxLjEyIDgxLjYyIDEzMS4xMiA4MS44OVExMzEuMTIgODMuNzkgMTMxLjcgODQuODhRMTMyLjI4IDg1Ljk3IDEzMy4zOCA4Ni40MlExMzQuNDggODYuODcgMTM2IDg2Ljg3UTEzNi44NyA4Ni44NyAxMzcuNTggODYuNzNRMTM4LjMgODYuNTggMTM4Ljg3IDg2LjI1UTEzOS40NCA4NS45MyAxMzkuODQgODUuNDRRMTQwLjI0IDg0Ljk2IDE0MC40MyA4NC4yOVExNDAuNjIgODMuNjIgMTQwLjYyIDgyLjc3UTE0MC42MiA4MS4zOSAxMzkuODYgODAuNDdRMTM5LjEgNzkuNTUgMTM3LjggNzguODhRMTM2LjUxIDc4LjIyIDEzNC45IDc3LjY1UTEzMy4yOSA3Ny4wOCAxMzEuNTYgNzYuNDNRMTI5LjgzIDc1Ljc4IDEyOC4yMiA3NC44OFExMjYuNjEgNzMuOTcgMTI1LjMyIDcyLjY0UTEyNC4wMiA3MS4zIDEyMy4yNiA2OS4zOFExMjIuNSA2Ny40NSAxMjIuNSA2NC43NFExMjIuNSA2MS40MyAxMjMuNTkgNTkuMDlRMTI0LjY5IDU2Ljc2IDEyNi42MSA1NS4yOVExMjguNTQgNTMuODIgMTMxLjAxIDUzLjEzUTEzMy40OCA1Mi40NCAxMzYuMjQgNTIuNDRRMTM5LjAzIDUyLjQ0IDE0MS40NSA1My4wOFExNDMuODYgNTMuNzEgMTQ1LjY3IDU1LjA5UTE0Ny40OCA1Ni40NiAxNDguNSA1OC42OFExNDkuNTIgNjAuOSAxNDkuNTMgNjQuMDZWNjUuMjlIMTQwLjQzVjY0LjYyUTE0MC40MyA2My4yNSAxNDAuMDIgNjIuMjhRMTM5LjYxIDYxLjMxIDEzOC43MyA2MC43N1ExMzcuODUgNjAuMjQgMTM2LjM3IDYwLjI0UTEzNS4wNSA2MC4yNCAxMzQuMTIgNjAuNjNRMTMzLjE4IDYxLjAzIDEzMi43MSA2MS44UTEzMi4yNCA2Mi41NyAxMzIuMjQgNjMuNzFRMTMyLjI0IDY1LjEyIDEzMyA2Ni4wN1ExMzMuNzcgNjcuMDMgMTM1LjA3IDY3LjY5UTEzNi4zNyA2OC4zNiAxMzcuOTggNjguOTJRMTM5LjU5IDY5LjQ5IDE0MS4zMSA3MC4xMlExNDMuMDMgNzAuNzUgMTQ0LjY0IDcxLjYzUTE0Ni4yNSA3Mi41MSAxNDcuNTYgNzMuODJRMTQ4Ljg2IDc1LjEzIDE0OS42MiA3Ny4wMVExNTAuMzkgNzguODkgMTUwLjM5IDgxLjU1UTE1MC4zOSA4Ni4xMSAxNDguNjMgODkuMDJRMTQ2Ljg4IDkxLjk0IDE0My43MyA5My4zMlExNDAuNTkgOTQuNzEgMTM2LjM3IDk0LjcxWk0xNTMuOTUgOTRWNTAuOThIMTYyLjU0Vjk0Wk0xNjcuMzcgNTguM1Y1MC45OEgxNzUuOTZWNTguM1pNMTY3LjM3IDk0VjYyLjY4SDE3NS45NlY5NFpNMTgwLjggMTA1LjI2VjYyLjY4SDE4Ny44N0wxODguNDcgNjYuNTdIMTg4LjgxUTE4OS44NSA2NC40NiAxOTEuNjQgNjMuMjFRMTkzLjQzIDYxLjk3IDE5Ni4xOSA2MS45N1ExOTkuNDMgNjEuOTcgMjAxLjUzIDYzLjc2UTIwMy42MiA2NS41NSAyMDQuNjUgNjkuMjRRMjA1LjY3IDcyLjkyIDIwNS42NyA3OC41OVEyMDUuNjcgODQuMTUgMjA0LjY2IDg3LjcyUTIwMy42NSA5MS4yOSAyMDEuNjIgOTNRMTk5LjYgOTQuNzEgMTk2LjUyIDk0LjcxUTE5NC44NSA5NC43MSAxOTMuNTUgOTQuMjJRMTkyLjI0IDkzLjczIDE5MS4zIDkyLjhRMTkwLjM2IDkxLjg3IDE4OS43NCA5MC42SDE4OS40MVYxMDUuMjZaTTE5My4xNCA4Ny4wNlExOTQuNDkgODcuMDYgMTk1LjMxIDg2LjMxUTE5Ni4xMyA4NS41NyAxOTYuNSA4NC4wNFExOTYuODcgODIuNSAxOTYuODcgODAuMDlWNzYuMjVRMTk2Ljg3IDczLjg1IDE5Ni41MSA3Mi4zMVExOTYuMTQgNzAuNzcgMTk1LjMzIDcwLjAzUTE5NC41MSA2OS4yOCAxOTMuMTMgNjkuMjhRMTkxLjc0IDY5LjI4IDE5MC45MSA3MC4xUTE5MC4wOCA3MC45MSAxODkuNzIgNzIuNDhRMTg5LjM3IDc0LjA0IDE4OS4zNyA3Ni4zNlY3OS45NlExODkuMzcgODEuNzQgMTg5LjU3IDgzLjA2UTE4OS43OCA4NC4zOSAxOTAuMjIgODUuMjdRMTkwLjY3IDg2LjE2IDE5MS40IDg2LjYxUTE5Mi4xMyA4Ny4wNiAxOTMuMTQgODcuMDZaTTIxOS43MiA5NC43MVEyMTYuNzQgOTQuNzEgMjE0LjU3IDk0LjA1UTIxMi40MSA5My4zOSAyMTEuMDEgOTIuMTZRMjA5LjYgOTAuOTMgMjA4LjkyIDg5LjIxUTIwOC4yNCA4Ny40OSAyMDguMjQgODUuMzZRMjA4LjI0IDg1LjExIDIwOC4yNiA4NC43MlEyMDguMjkgODQuMzMgMjA4LjM0IDgzLjk1SDIxNi4xM1EyMTYuMDggODQuMzQgMjE2LjA4IDg0LjU5UTIxNi4wOCA4NC44NSAyMTYuMDggODUuMTJRMjE2LjEgODYuMTggMjE2LjUyIDg2Ljk2UTIxNi45NSA4Ny43NCAyMTcuNzcgODguMTZRMjE4LjU5IDg4LjU3IDIxOS43MyA4OC41N1EyMjAuNjkgODguNTcgMjIxLjQ4IDg4LjI3UTIyMi4yNiA4Ny45NyAyMjIuNzMgODcuMzFRMjIzLjIgODYuNjQgMjIzLjIgODUuNThRMjIzLjIgODQuMjIgMjIyLjMyIDgzLjQ2UTIyMS40NCA4Mi42OSAyMjAuMDMgODIuMThRMjE4LjYxIDgxLjY3IDIxNi45OSA4MS4xMlEyMTUuNTEgODAuNjQgMjE0LjA0IDc5Ljk4UTIxMi41OCA3OS4zMiAyMTEuMzYgNzguMjdRMjEwLjE0IDc3LjIxIDIwOS40IDc1LjU5UTIwOC42NyA3My45NiAyMDguNjcgNzEuNTNRMjA4LjY3IDY4Ljk3IDIwOS41NSA2Ny4xN1EyMTAuNDQgNjUuMzcgMjEyLjAyIDY0LjJRMjEzLjYgNjMuMDQgMjE1LjY3IDYyLjVRMjE3LjczIDYxLjk3IDIyMC4wNSA2MS45N1EyMjIuMzMgNjEuOTcgMjI0LjI5IDYyLjQ4UTIyNi4yNSA2MyAyMjcuNzIgNjQuMDRRMjI5LjIgNjUuMDggMjMwLjAxIDY2LjYyUTIzMC44MiA2OC4xNSAyMzAuODIgNzAuMThRMjMwLjgyIDcwLjU5IDIzMC43OSA3MS4wOVEyMzAuNzcgNzEuNTggMjMwLjcyIDcxLjkzSDIyMi45OFY3MC45N1EyMjIuOTggNjkuOTggMjIyLjU5IDY5LjM2UTIyMi4xOSA2OC43NCAyMjEuNDkgNjguNDJRMjIwLjc4IDY4LjExIDIxOS44NCA2OC4xMVEyMTkuMjEgNjguMTEgMjE4LjY0IDY4LjI2UTIxOC4wOCA2OC40MiAyMTcuNjUgNjguNzVRMjE3LjIzIDY5LjA5IDIxNi45OCA2OS41NlEyMTYuNzQgNzAuMDMgMjE2Ljc0IDcwLjdRMjE2Ljc0IDcxLjc4IDIxNy41IDcyLjQ2UTIxOC4yNSA3My4xNSAyMTkuNSA3My42UTIyMC43NSA3NC4wNiAyMjIuMiA3NC41N1EyMjMuNzUgNzUuMDcgMjI1LjQxIDc1LjY4UTIyNy4wNyA3Ni4yOCAyMjguNDggNzcuMjhRMjI5Ljg5IDc4LjI3IDIzMC43NiA3OS45UTIzMS42MyA4MS41MyAyMzEuNjMgODQuMVEyMzEuNjMgODYuOTcgMjMwLjczIDg4Ljk5UTIyOS44MyA5MS4wMSAyMjguMjMgOTIuMjhRMjI2LjYyIDkzLjU0IDIyNC40NSA5NC4xM1EyMjIuMjggOTQuNzEgMjE5LjcyIDk0LjcxWiIvPjwvc3ZnPg==">"""
CSS = """@import url("https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..100,400..800&display=swap");
:root{--claret:#7b1535;--apricot:#ffc9a3;--petrol:#0f4c5c;--ink:#0a2f39}
.stApp,.stApp p,.stApp li,.stApp label,.stApp input,.stApp button{font-family:Archivo,system-ui,sans-serif}
.stApp h1,.stApp h2,.stApp h3,.stMetric [data-testid=stMetricValue],.stMetric [data-testid=stMetricValue] *{font-family:Archivo,"Arial Narrow",sans-serif!important;font-stretch:75%;font-weight:800!important;letter-spacing:-.005em}
.stApp h3{color:var(--petrol);font-size:28px}
[data-testid=stHeader]{background:transparent}[data-testid=stHeader] *{color:var(--apricot)}[data-testid=stToolbarActionButtonIcon]{filter:brightness(0) invert(1) sepia(1) saturate(2.2) hue-rotate(-28deg)}[data-testid=stCaptionContainer],[data-testid=stCaptionContainer] p{color:#48626a!important;opacity:1}
[data-testid=stMainBlockContainer]{padding-top:0;max-width:1240px}
[data-testid=stMain]{overflow-x:clip}
.ts-top{background:var(--claret);color:var(--apricot);box-shadow:0 0 0 100vmax var(--claret);clip-path:inset(0 -100vmax -1px);padding:52px 0 28px}
.ts-top>div{display:flex;flex-wrap:wrap;gap:22px 48px;align-items:flex-end;justify-content:space-between}.ts-top .logo{width:min(270px,66vw);display:block}
.ts-top h1{font-size:clamp(28px,4vw,40px)!important;line-height:1.05;margin:0;padding:0 0 6px;color:var(--apricot)}
.ts-top p{margin:10px 0 0;font-size:17px;line-height:1.5}
.stMetric [data-testid=stMetricValue]{font-size:42px;color:var(--petrol)}
.stTabs button[role=tab] p{font-size:17px;font-weight:600}
.ts-slip{--n:12px;--cut:112px;position:relative;isolation:isolate;padding:22px 30px 24px;background:var(--petrol);color:#fff;font:400 16px/1.5 Archivo,system-ui,sans-serif;-webkit-mask:radial-gradient(circle var(--n) at 0 var(--cut),#0000 98%,#000) left/51% calc(100% + 2px) no-repeat,radial-gradient(circle var(--n) at 100% var(--cut),#0000 98%,#000) right/51% calc(100% + 2px) no-repeat;mask:radial-gradient(circle var(--n) at 0 var(--cut),#0000 98%,#000) left/51% calc(100% + 2px) no-repeat,radial-gradient(circle var(--n) at 100% var(--cut),#0000 98%,#000) right/51% calc(100% + 2px) no-repeat}
.ts-slip.fun{color:var(--petrol)}
.ts-slip.fun::before{content:"";position:absolute;z-index:-1;inset:3px;background:#fff;--m:15px;--c:109px;-webkit-mask:radial-gradient(circle var(--m) at -3px var(--c),#0000 98%,#000) left/51% calc(100% + 2px) no-repeat,radial-gradient(circle var(--m) at calc(100% + 3px) var(--c),#0000 98%,#000) right/51% calc(100% + 2px) no-repeat;mask:radial-gradient(circle var(--m) at -3px var(--c),#0000 98%,#000) left/51% calc(100% + 2px) no-repeat,radial-gradient(circle var(--m) at calc(100% + 3px) var(--c),#0000 98%,#000) right/51% calc(100% + 2px) no-repeat}
.ts-slip .hd{display:flex;justify-content:space-between;align-items:center;gap:12px;height:90px;padding-bottom:18px;border-bottom:2px dashed;margin-bottom:16px;border-color:color-mix(in srgb,currentColor 55%,transparent)}
.ts-slip .hd div{font-weight:700;line-height:1.3}
.ts-slip .hd strong{font:800 58px/1 Archivo,"Arial Narrow",sans-serif;font-stretch:75%;letter-spacing:-.01em}
.ts-slip .leg{margin-bottom:16px;font-size:14px;line-height:1.45;font-weight:500}
.ts-slip .leg b{display:flex;justify-content:space-between;gap:12px;font-size:17px;line-height:1.35;font-weight:700;font-variant-numeric:tabular-nums}
.ts-slip .ft{border-top:1px solid;padding-top:12px}.ts-slip .ft div{margin-top:4px}
.ts{font:400 16px/1.55 Archivo,system-ui,sans-serif;color:var(--ink)}.ts p{margin:0;max-width:70ch}
.ts .big{font:800 46px/1 Archivo,"Arial Narrow",sans-serif;font-stretch:75%;letter-spacing:-.01em;display:block;white-space:nowrap}
.ts h2{font-size:30px!important;line-height:1.1;color:var(--petrol);margin:0;padding:0}
[data-testid=stElementContainer]:has(.ts-top){position:relative;z-index:3}
[data-testid=stElementContainer]:has(.ts-slim){position:sticky;top:0;z-index:2;margin-top:calc(-56px - 1rem)}
.ts-slim{height:56px;display:flex;align-items:center;gap:18px;background:var(--claret);color:var(--apricot);box-shadow:0 0 0 100vmax var(--claret);clip-path:inset(0 -100vmax)}
.ts-slim .logo{height:38px;display:block}.ts-slim span{font:600 15px/1.2 Archivo,system-ui,sans-serif}
@media(max-width:700px){.ts-slim span{display:none}}
.ts-note{border:3px solid var(--petrol);color:var(--petrol);padding:18px 22px;font:700 18px/1.4 Archivo,system-ui,sans-serif}
.ts-score{background:var(--claret);color:var(--apricot);display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:22px 28px;padding:26px 30px;font-weight:500}
.ts-tab{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}.ts-tab th{text-align:right;font-weight:600;font-size:14px;line-height:1.3;color:#48626a;padding:8px 12px;border:0;border-bottom:3px solid var(--petrol);vertical-align:bottom}.ts-tab td{text-align:right;padding:13px 12px;border:0;border-bottom:1px solid #b9c6ca}.ts-tab td:first-child{font:800 24px/1.1 Archivo,"Arial Narrow",sans-serif;font-stretch:75%;color:var(--petrol)}.ts-tab :is(th,td):first-child{text-align:left;padding-left:0}
.ts-row{display:grid;grid-template-columns:136px minmax(0,1fr) 124px;margin-bottom:14px;background:#fdf3ec}
.ts-row .st{background:var(--petrol);color:#fff;padding:16px 18px;font-size:14px;font-weight:600;line-height:1.35;-webkit-mask:radial-gradient(circle 9px at 100% 50%,#0000 98%,#000);mask:radial-gradient(circle 9px at 100% 50%,#0000 98%,#000);display:flex;flex-direction:column;justify-content:center}
.ts-row .st .big{font-size:40px;margin:3px 0 5px}.ts-row.fun .st{-webkit-mask:none;mask:none;background:#fff;color:var(--petrol);box-shadow:inset 0 0 0 3px var(--petrol)}
.ts-row .lg{padding:14px 20px;display:grid;gap:9px;align-content:center;font-size:14px;line-height:1.4}.ts-row .lg b{display:block;font-size:16px}.ts-row .lg time{color:#48626a}
.ts-row .rs{padding:14px 18px 14px 0;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;gap:7px;font-weight:700;font-variant-numeric:tabular-nums}
.ts-tag{border:2px solid var(--petrol);color:var(--petrol);background:#fff;padding:6px 10px;font-size:14px;line-height:1.1;font-weight:700}.ts-tag.won{background:var(--petrol);color:#fff}.ts-tag.open{border-style:dashed}
.ts-how{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:36px 56px;align-items:start;padding-top:10px}
.ts-rules{display:grid}.ts-rules div{padding:15px 0;border-top:1px solid #b9c6ca}.ts-rules div:first-child{border-top:3px solid var(--petrol)}.ts-rules b{display:block;font:800 23px/1.15 Archivo,"Arial Narrow",sans-serif;font-stretch:75%;color:var(--petrol);margin-bottom:3px}
.ts-eg{background:#fdf3ec;padding:26px 28px;display:grid;gap:16px}.ts-eg .bar{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:11px 15px;font-weight:600;white-space:nowrap}.ts-eg .bar b{font:800 30px/1 Archivo,"Arial Narrow",sans-serif;font-stretch:75%}.ts-eg .f{border:3px solid var(--petrol);color:var(--petrol);background:#fff}.ts-eg .m{background:var(--petrol);color:#fff}
.ts-key{display:grid;grid-template-columns:1fr 1fr;gap:14px}.ts-key span{padding:18px 14px;font-weight:700;text-align:center;line-height:1.3;background:var(--petrol);color:#fff;border:3px solid var(--petrol)}.ts-key span+span{background:#fff;color:var(--petrol)}
.ts-test{background:var(--petrol);color:#fff;padding:32px 34px;margin-top:40px;display:grid;gap:22px}.ts-test h2{color:#fff}.ts-nums{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:20px 32px;font-weight:500;line-height:1.4}.ts-nums .big{font-size:56px;color:var(--apricot);margin-bottom:5px}
.ts-two{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:28px 56px;margin-top:36px}.ts-two>div{border-top:3px solid var(--petrol);padding-top:14px;display:grid;gap:8px}
@media(max-width:700px){.ts-how{grid-template-columns:minmax(0,1fr)}.ts-row{grid-template-columns:104px minmax(0,1fr)}.ts-row .st{grid-row:1/3;padding:14px 12px}.ts-row .st .big{font-size:32px}.ts-row .lg{padding:14px 14px 8px}.ts-row .rs{flex-direction:row;justify-content:flex-start;align-items:center;padding:0 14px 14px}.ts-score{grid-template-columns:1fr 1fr;padding:22px 20px}.ts .big{font-size:36px}.ts-test{padding:26px 20px}.ts-eg{padding:22px 18px}
.ts-tab thead{display:none}.ts-tab tr{display:grid;border-bottom:1px solid #b9c6ca;padding:12px 0}.ts-tab td{display:flex;justify-content:space-between;gap:16px;padding:3px 0;border:0}.ts-tab td:not(:first-child)::before{content:attr(data-l);color:#48626a;text-align:left}}"""
st.set_page_config(page_title="Three Slips", page_icon=ICON, layout="wide")
st.html(f"<style>{CSS}</style>")
f = Path(__file__).parent / "data" / "slips.json"
weeks = [w for w in (json.loads(f.read_text())["weeks"] if f.exists() else []) if w.get("v") == 2]
when = lambda s, fmt="%a %b %d, %H:%M": datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Toronto")).strftime(fmt)
money = lambda v: f"{'−' if v < 0 else '+'}\\${abs(v):.2f}"


def card(s, made):
    plain = lambda v: money(v).replace("\\", "")
    legs = "".join(f"<div class='leg'><b><span>{escape(x['label'])}</span><span>{x['odds']:.2f}</span></b>" + (f"({x['result']}) " if x.get("result") else "") +
                   f"{escape(x['home'])} v {escape(x['away'])}<br>{escape(x['league'])}, {when(x['kickoff'])}<br>Fair price {1 / x['chance']:.2f}</div>" for x in s["legs"])
    st.html(f"""<div class="ts-slip {'' if s['value'] else 'fun'}"><div class="hd"><div>{s['target']} slip<br>{'Passes the value test' if s['value'] else 'For fun only. Not enough value.'}</div><strong>{s['odds']:.2f}</strong></div>{legs}
<div class="ft"><div>Chance it lands: <b>1 in {1 / s['chance']:.1f}</b></div><div>Expected return per $100: <b>{plain(s['edge'] * 100)}</b></div><div>Worth it only at <b>{(1 + MIN_SLIP_EDGE) / s['chance']:.2f} or higher</b> on your bet365 slip.</div></div></div>""")
    mine = st.number_input("Total odds bet365 shows you", min_value=1.01, value=None, step=0.05, placeholder="e.g. 4.60", key=f"{made}{s['target']}")
    if mine:
        e = mine * s["chance"] - 1
        st.write(f"At {mine:.2f}, expected return is **{money(e * 100)}** per \\$100. " + ("Passes." if e >= MIN_SLIP_EDGE else "Doesn't pass."))


STAKE = 10
cash = lambda v: f"{'−' if v < -0.004 else '+' if v > 0.004 else ''}${abs(v):.2f}"
plural = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
ended = lambda s: max(x["kickoff"] for x in s["legs"])
slips = [{**s, "made": w["made"]} for w in weeks for s in w["slips"]]


def show(body):
    st.html(f"<div class='ts'>{body}</div>")


def table(rows):
    cell = lambda k, v: f"<td data-l='{escape(k)}'>{escape(str(v))}</td>"
    show("<table class='ts-tab'><thead><tr>" + "".join(f"<th>{escape(k)}</th>" for k in rows[0]) + "</tr></thead><tbody>" +
         "".join("<tr>" + "".join(cell(k, v) for k, v in row.items()) + "</tr>" for row in rows) + "</tbody></table>")


def totals(done):
    profit = sum(s["returned"] - 1 for s in done) * STAKE
    spread = sum(s["chance"] * (1 - s["chance"]) * s["odds"] ** 2 for s in done) ** 0.5
    return {"profit": profit, "roi": profit / (len(done) * STAKE) * 100, "won": sum(s["status"] == "won" for s in done),
            "expected": sum(s["chance"] for s in done), "luck": 1.96 * spread * STAKE}


so_far = ""
settled = [s for s in slips if s["status"] in ("won", "lost")]
if settled:
    t = totals(settled)
    so_far = f"<p><b>Record so far:</b> {t['won']} of {plural(len(settled), 'slip')} won, {cash(t['profit'])} at ${STAKE} a slip. Details are in the Record tab.</p>"
st.html(f"<div class='ts-top'><div>{LOGO}<h1>Three slips a week, priced at bet365</h1></div>{so_far}</div>")
st.html(f"<div class='ts-slim' aria-hidden='true'>{LOGO}<span>Three slips a week, priced at bet365</span></div>")
now, rec, how = st.tabs(["This week", "Record", "How it works"])
with now:
    if not weeks:
        show("<div class='ts-note'>The first bet365 slips appear after the next update.</div>")
    else:
        w = weeks[0]
        st.caption(f"Made {when(w['made'])} Toronto time. Compared {w['compared']} bet365 prices across {w['matches']} matches. Ontario prices can differ, so check yours, and the team news, before betting.")
        if not any(s["value"] for s in w["slips"]):
            st.write("**Nothing passes the value test this week, so the best bet is no bet.** That is normal.")
        for col, s in zip(st.columns(3), w["slips"]):
            with col:
                card(s, w["made"])
        if w.get("best"):
            st.subheader("Best single prices this week")
            st.dataframe([{"Bet": x["label"], "Match": f"{x['home']} v {x['away']}", "Type": TYPES[x["type"]], "bet365": f"{x['odds']:.2f}",
                           "Fair price": f"{1 / x['chance']:.2f}", "Return per $100": f"+${x['edge'] * 100:.2f}"} for x in w["best"]], hide_index=True, width="stretch")
with rec:
    st.write("Every slip is saved when it's made and never changed. Results are filled in automatically after the matches.")
    if not slips:
        show("<div class='ts-note'>The record starts with the first slips.</div>")
    else:
        view = st.radio("Show", ["All slips", "Passed the value test", "For fun only"], horizontal=True)
        group = [s for s in slips if view == "All slips" or s["value"] == (view == "Passed the value test")]
        done = sorted((s for s in group if s["status"] in ("won", "lost")), key=ended)
        waiting = sum(s["status"] == "open" for s in group)
        if not done:
            show(f"<div class='ts-score' style='display:block'><span class='big'>No results yet.</span><div style='margin-top:8px'>{plural(waiting, 'slip')} waiting.</div></div>")
        else:
            t = totals(done)
            show("<div class='ts-score'>" + "".join(f"<div><span class='big'>{v}</span>{k}</div>" for k, v in (
                (f"Profit at ${STAKE} a slip", cash(t["profit"])), ("Return per $100 staked", cash(t["roi"])), ("Slips won", f"{t['won']} of {len(done)}"), ("Wins expected", f"{t['expected']:.1f}"))) + "</div>")
            st.write(f"{plural(waiting, 'slip')} still waiting. Luck alone could easily move the profit by about **\\${t['luck']:.0f}** either way after this many slips, so " +
                     ("it's **too early to judge**." if abs(t["profit"]) < t["luck"] else "this result is **bigger than luck usually explains**."))
            run, line = 0, []
            for i, s in enumerate(done, 1):
                gain = (s["returned"] - 1) * STAKE
                run += gain
                line.append({"n": i, "Running profit": round(run, 2), "Slip": f"{s['target']} at {s['odds']:.2f}", "Result": s["status"], "This slip": cash(gain), "Finished": when(ended(s), "%b %d, %Y")})
            st.subheader("Running profit")
            base = alt.Chart(alt.Data(values=[{"n": 0, "Running profit": 0, "Slip": "Start", "Result": "", "This slip": "", "Finished": ""}] + line))
            x = alt.X("n:Q", title="Slips settled", axis=alt.Axis(tickMinStep=1, grid=False, format="d"))
            plot = base.mark_line(color="#7b1535", strokeWidth=2).encode(x=x, y=alt.Y("Running profit:Q", title="Profit ($)"))
            dots = base.mark_circle(color="#7b1535", size=70).encode(x=x, y="Running profit:Q", tooltip=["Slip:N", "Result:N", "This slip:N", alt.Tooltip("Running profit:Q", format="$.2f"), "Finished:N"])
            zero = alt.Chart(alt.Data(values=[{"y": 0}])).mark_rule(color="#6f8a92", strokeDash=[4, 4]).encode(y="y:Q")
            st.altair_chart(zero + plot + dots, width="stretch")
            st.subheader("By target")
            rows = []
            for name in ("3/1", "5/1", "10/1"):
                g = [s for s in done if s["target"] == name]
                if g:
                    t = totals(g)
                    rows.append({"Target": name, "Settled": len(g), "Won": t["won"], "Wins expected": f"{t['expected']:.1f}", "Profit": cash(t["profit"])})
            table(rows)
        legs = list({(x["event"], x["market"], x["outcome"]): x for s in group for x in s["legs"]}.values())
        rows = []
        for t, name in TYPES.items():
            d = [x for x in legs if x["type"] == t and x.get("result") in ("won", "lost")]
            late = [x for x in legs if x["type"] == t and "late_chance" in x]
            if d or late:
                rows.append({"Bet type": name, "Legs settled": len(d), "Won": sum(x["result"] == "won" for x in d), "Wins expected": f"{sum(x['chance'] for x in d):.1f}",
                             "Still good value before kickoff": f"{sum(x['odds'] * x['late_chance'] > 1 for x in late)} of {len(late)}"})
        if rows:
            st.subheader("By bet type")
            st.write("The last column is the best early sign. If most legs of a type are no longer good value by kickoff, the tips for that type aren't working, even if some have won.")
            table(rows)
        st.subheader("Every slip")
        mark = {"won": "✓ ", "lost": "✗ ", "void": "(void) "}
        show("".join(f"""<div class="ts-row {'' if s['value'] else 'fun'}"><div class="st">{s['target']} slip<span class="big">{s['odds']:.2f}</span>{'Passed' if s['value'] else 'For fun'}</div>
<div class="lg"><time>{when(s['made'], '%b %d, %Y')}</time>{''.join(f"<div><b>{mark.get(x.get('result'), '')}{escape(x['label'])}</b>{escape(x['home'])} v {escape(x['away'])}</div>" for x in s['legs'])}</div>
<div class="rs"><span class="ts-tag {s['status']}">{ {'open': 'Waiting', 'void': 'Void', 'won': '✓ Won', 'lost': '✗ Lost'}[s['status']]}</span>{cash((s['returned'] - 1) * STAKE) if s['status'] in ('won', 'lost') else ''}</div></div>""" for s in group))
with how:
    rules = (("Fair price", "Comes from Pinnacle's odds with its margin removed. Its prices are among the most accurate."),
             ("Bet types compared", "Match result, match goals, both teams to score, team goals, match corners and team corners."),
             ("A leg has value", "When bet365 pays more than the fair price. A gap over 8% is ignored, because it is usually a wrong or old price."),
             ("One leg per match", "Bets in the same match affect each other."),
             ("A slip passes", "When no leg is below fair price and the whole slip is at least 3% in your favour."))
    example = ""
    if weeks and (weeks[0].get("best") or weeks[0]["slips"]):
        x = (weeks[0].get("best") or weeks[0]["slips"][0]["legs"])[0]
        good, best = 1 / x["chance"], max(x["odds"], 1 / x["chance"])
        example = f"""<div><h2>An example from this week</h2><p style="margin-top:6px">{escape(x['label'])}, {escape(x['home'])} v {escape(x['away'])}</p></div>
<div style="display:grid;gap:8px"><div class="bar f" style="width:{good / best * 100:.0f}%">Fair price <b>{good:.2f}</b></div><div class="bar m" style="width:{x['odds'] / best * 100:.0f}%">bet365 pays <b>{x['odds']:.2f}</b></div></div>
<p>That gap is worth <b>{cash(x['edge'] * 100)}</b> per $100, if the fair price is right.</p>"""
    show(f"""<div class="ts-how"><div class="ts-rules">{''.join(f'<div><b>{k}</b>{v}</div>' for k, v in rules)}</div>
<div class="ts-eg">{example}<h2>Reading the slips</h2><div class="ts-key"><span>Solid: passes the value test</span><span>Outlined: for fun only</span></div></div></div>
<div class="ts-test"><h2>What was tested</h2><p>bet365's match result and over/under 2.5 goals prices, from 2019 to 2025, measured against closing odds.</p>
<div class="ts-nums"><div><span class="big">+$1.90</span>per $100 for slips that passed, give or take $3.10</div><div><span class="big">45 of 240</span>weeks had a slip that passed</div><div><span class="big">−$0.40</span>per $100 for three slips every week regardless</div></div><p><b>Neither result is a proven profit.</b></p></div>
<div class="ts-two"><div><h2>What wasn't</h2><p>Team goals, both teams to score and corners, because no past odds were available. The Record tab tracks each type so we can find out.</p></div>
<div><h2>Staking</h2><p>The same small amount each time. Never raise it to win back losses.</p></div></div>""")
st.divider()
st.caption("For adults of legal betting age (19 in Ontario). If betting stops being fun, ConnexOntario is free at any hour: 1-866-531-2600.")
