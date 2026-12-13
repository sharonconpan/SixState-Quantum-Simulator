# Author: Francesco Fiorini & Rostyslav Schiavini Yadzhak

import sys

from qiskit_ibm_runtime.fake_provider import FakeProviderForBackendV2
from execution.six_state import SixState

DENSITIES = [0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1]

## Ask until the user types an integer inside [minimum, maximum]
def ask_int(prompt, minimum, maximum=None):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum and (maximum is None or value <= maximum):
                return value
        except ValueError:
            pass
        limit = "" if maximum is None else " and <= {0}".format(maximum)
        print("Please insert an integer >= {0}{1}".format(minimum, limit))

def main():
    # Windows uses cp1252 when output is redirected, which cannot print the emojis
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    message_length = ask_int("Insert the message length: ", 1)
    N_simulazioni = ask_int("Insert the simulations number: ", 1)
    e_ch = 0

    list_fake = FakeProviderForBackendV2()
    backends = list_fake.backends()

    for i in range(len(backends)):
        print("{0}. {1}".format(i,str(backends[i].backend_name)))

    i = ask_int("Insert the index corresponding to the chosen backend: ", 0, len(backends) - 1)

    ss=SixState('',message_length,e_ch,backends[i])

    for k in DENSITIES:
        for _ in range(N_simulazioni):
            ss.run_simulation(density=k)

if __name__ == "__main__":
    main()
