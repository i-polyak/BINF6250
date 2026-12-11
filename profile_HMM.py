# The order of the methods is the order the data flows through them:
# read_msa() → __init__() → classify_columns() → build_states() → allowed_transitions() → label_paths() → count_paths() → 
#       → estimate_emissions() / estimate_transitions() → profile_forward() / profile_viterbi() → log_odds() → classify() → export_json()

from HMM import HMM, to_json   # starter file (decision 8)

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"   # 20 letters (decision 5)


def read_msa(path: str) -> dict[str, str]:
    """Read an aligned FASTA file into {name: aligned_sequence}.

    Args:
        path (str): path to a FASTA file (training MSA or test sequences)

    Returns:
        dict[str, str]: sequence name -> sequence, gaps kept as '-'

    Examples:
        >>> read_msa("phmm_train_motif1.fasta")["seq2"]
        'V---N'
    """
    ...


class ProfileHMM(HMM):
    """Profile HMM built from a multiple sequence alignment.

    Inherits from HMM (HMM.py). The five inherited algorithms are not changed.
    __init__ and the parameter setters are replaced (decision 8).
    """

    def __init__(self, msa: dict[str, str], pseudo_emit: float = 1.0,
                 pseudo_trans: float = 1.0, alphabet: str = AMINO_ACIDS) -> None:
        """Build the topology and estimate all parameters from the MSA.

        Args:
            msa (dict[str, str]): output of read_msa()
            pseudo_emit (float): b for match emissions (decision 5)
            pseudo_trans (float): alpha for allowed transitions (decision 7)
            alphabet (str): emission alphabet

        Examples:
            >>> phmm = ProfileHMM(read_msa("phmm_train_motif1.fasta"))
            >>> phmm.L
            3
        """
        ...

    # setters for hidden_states, init_probs, trans_probs, emit_probs
    # (replaced: keep a list of state names, allow D states with no emissions)

    def classify_columns(self) -> list[bool]:
        """Mark each MSA column as match (True) or insert (False). Decisions 1, 2.

        Returns:
            list[bool]: one entry per column

        Examples:
            >>> phmm.classify_columns()      # motif1
            [True, True, False, False, True]
        """
        ...

    def build_states(self) -> list[str]:
        """List all 3L+3 state names in a fixed order. Decision 3.

        Returns:
            list[str]: e.g. ['M0', 'I0', 'M1', 'I1', 'D1', ..., 'M4']

        Examples:
            >>> len(phmm.build_states())     # motif1, L = 3
            12
        """
        ...

    def allowed_transitions(self) -> dict[str, list[str]]:
        """For each state, the states it is allowed to move to. Decision 4.

        Returns:
            dict[str, list[str]]: from_state -> list of to_states

        Examples:
            >>> phmm.allowed_transitions()["D2"]
            ['D3', 'M3', 'I2']
        """
        ...

    def label_paths(self) -> dict[str, list[tuple[str, str | None]]]:
        """Turn each aligned sequence into its state path (Phase 1 by hand).

        Returns:
            dict: seq name -> list of (state, letter); letter is None for D states

        Examples:
            >>> phmm.label_paths()["seq2"]
            [('M0', None), ('M1', 'V'), ('D2', None), ('M3', 'N'), ('M4', None)]
        """
        ...

    def count_paths(self) -> tuple[dict, dict]:
        """Count emissions and transitions over all labelled paths (Phase 1 table).

        Returns:
            tuple: (emit_counts, trans_counts), both dict of dict of int

        Examples:
            >>> emit_counts, trans_counts = phmm.count_paths()
            >>> emit_counts["M1"]
            {'V': 3, 'I': 1}
            >>> trans_counts["M1"]
            {'M2': 3, 'D2': 1}
        """
        ...

    def estimate_emissions(self, emit_counts: dict) -> dict[str, dict[str, float]]:
        """Match states use (count + b)/(total + 20b); insert states uniform 1/20;
        D states have no row. Decisions 5, 6.

        Examples:
            >>> round(phmm.emit_probs["M1"]["V"], 3)    # 4/24
            0.167
        """
        ...

    def estimate_transitions(self, trans_counts: dict) -> dict[str, dict[str, float]]:
        """(count + alpha) over allowed arrows only; forbidden arrows = 0. Decision 7.

        Examples:
            >>> round(phmm.trans_probs["M1"]["M2"], 3)  # 4/7
            0.571
        """
        ...

    def profile_forward(self, sequence: str) -> tuple[float, dict]:
        """Log P(sequence | model), summed over all paths, D states at the same
        position, End included (Durbin p.153). Decisions 8, 9.

        Returns:
            tuple: (log_prob, forward lattice)
        """
        ...

    def profile_viterbi(self, sequence: str) -> tuple[float, list[str]]:
        """Best single path and its log probability. Decisions 8, 9.

        Returns:
            tuple: (log_prob, list of state names from M0 to End)
        """
        ...

    def log_odds(self, sequence: str) -> float:
        """profile_forward log prob minus uniform null, len(sequence) * log(1/20). Decision 10."""
        ...

    def classify(self, sequence: str, threshold: float = 0.0) -> bool:
        """True if log_odds(sequence) > threshold. Decision 11."""
        ...

    def export_json(self) -> dict[str, str]:
        """init, trans and emit as JSON strings using to_json() from HMM.py."""
        ...

# didn't include a profile_backward() because instructions only require Forward and Viterbi, and Backward is needed for Baum-Welch, which we deferred