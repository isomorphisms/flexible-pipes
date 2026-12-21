BEGIN {
    executable = "execve(\"" ike "\", "
    expected = executable "[\"" ike "\", \"accept\"], "
    alternate = ", \"" ike "\", "
    if (program != "") {
        emitted = "execve(\"" grease "\", [\"" grease "\", \"" program "\", \"" attempt "\"], "
    }
}
function observe(line, trace) {
    if (emitted != "" && index(line, emitted) == 1 && line ~ / = 0$/) {
        program_launches++
    }
    if (trace == actual && line ~ /^(execve(at)?\(|<\.\.\. execve(at)? resumed>).* = 0$/) {
        replaced = 1
    }
    if (index(line, executable) == 1 || (index(line, "execveat(") == 1 && index(line, alternate))) {
        launches++
        if (index(line, expected) == 1 && line ~ / = 0$/) {
            actual = trace
        }
    }
    if (line == "+++ exited with 0 +++" && trace == actual) {
        completed = 1
    }
}
{
    while ((read_status = (getline line < $0)) > 0) {
        observe(line, $0)
    }
    if (read_status < 0) {
        print "could not read the Ike process trace" > "/dev/stderr"
        invalid_trace = 1
    }
    close($0)
}
END {
    if (invalid_trace || launches != 1 || replaced || !completed) {
        print "expected one successful pinned Ike accept launch and its zero exit" > "/dev/stderr"
        exit 1
    }
    if (emitted != "" && program_launches != 1) {
        print "expected one successful launch of the prepared Grease program" > "/dev/stderr"
        exit 1
    }
    sub(/^.*\.exec\./, "", actual)
    if (actual !~ /^[0-9]+$/) {
        print "Ike trace filename lacks a process ID" > "/dev/stderr"
        exit 1
    }
    printf "ike_exec_pid\t%s\nike_exec_path\t%s\nike_exec_target\taccept\nike_exec_exit\t0\n", actual, ike
    if (emitted != "") {
        printf "prepared_program\t%s\n", program
    }
}
