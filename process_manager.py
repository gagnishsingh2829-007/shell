"""
Low-level process management using direct OS system calls.
Implements fork, exec, wait, pipe, and I/O redirection.
"""
import os
import sys
import signal
from typing import Optional, Tuple, List
from logger import get_logger

logger = get_logger(__name__)

# Check if fork is available (Unix systems)
HAS_FORK = hasattr(os, 'fork')


def execute_command(
    command: List[str],
    stdin_fd: Optional[int] = None,
    stdout_fd: Optional[int] = None,
    stderr_fd: Optional[int] = None,
    capture_output: bool = False,
    wait_for_completion: bool = True
) -> Tuple[bool, str, str]:
    """
    Execute a command using fork/exec system calls.
    
    Args:
        command: List of command and arguments [cmd, arg1, arg2, ...]
        stdin_fd: File descriptor for stdin redirection (None = use parent's stdin)
        stdout_fd: File descriptor for stdout redirection (None = use parent's stdout)
        stderr_fd: File descriptor for stderr redirection (None = use parent's stderr)
        capture_output: If True, capture stdout and stderr
        wait_for_completion: If True, wait for child process to complete
    
    Returns:
        Tuple of (success, stdout, stderr)
    """
    if not command:
        return False, "", "Empty command"
    
    # Windows fallback: use subprocess if fork is not available
    if not HAS_FORK:
        import subprocess
        try:
            stdin_input = None
            if stdin_fd is not None:
                stdin_input = os.fdopen(stdin_fd, 'r')
            
            stdout_output = None
            if stdout_fd is not None:
                stdout_output = os.fdopen(stdout_fd, 'w')
            elif not capture_output:
                stdout_output = None
            
            stderr_output = None
            if stderr_fd is not None:
                stderr_output = os.fdopen(stderr_fd, 'w')
            elif not capture_output:
                stderr_output = None
            
            if capture_output:
                result = subprocess.run(
                    command,
                    stdin=stdin_input,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    check=False
                )
                return result.returncode == 0, result.stdout, result.stderr
            else:
                result = subprocess.run(
                    command,
                    stdin=stdin_input,
                    stdout=stdout_output,
                    stderr=stderr_output,
                    check=False
                )
                if stdin_input:
                    stdin_input.close()
                if stdout_output:
                    stdout_output.close()
                if stderr_output:
                    stderr_output.close()
                return result.returncode == 0, "", ""
        except Exception as e:
            logger.exception(f"Command execution error: {e}")
            return False, "", str(e)
    
    # Create pipes for output capture if needed
    stdout_pipe = None
    stderr_pipe = None
    
    if capture_output:
        stdout_pipe = os.pipe()
        stderr_pipe = os.pipe()
    
    # Fork a new process
    pid = os.fork()
    
    if pid == 0:
        # Child process
        try:
            # Redirect stdin if specified
            if stdin_fd is not None:
                os.dup2(stdin_fd, sys.stdin.fileno())
                os.close(stdin_fd)
            
            # Redirect stdout
            if capture_output:
                os.close(stdout_pipe[0])  # Close read end in child
                os.dup2(stdout_pipe[1], sys.stdout.fileno())
                os.close(stdout_pipe[1])
            elif stdout_fd is not None:
                os.dup2(stdout_fd, sys.stdout.fileno())
                os.close(stdout_fd)
            
            # Redirect stderr
            if capture_output:
                os.close(stderr_pipe[0])  # Close read end in child
                os.dup2(stderr_pipe[1], sys.stderr.fileno())
                os.close(stderr_pipe[1])
            elif stderr_fd is not None:
                os.dup2(stderr_fd, sys.stderr.fileno())
                os.close(stderr_fd)
            
            # Execute the command
            # Try execvp first (searches PATH), then execv
            try:
                os.execvp(command[0], command)
            except FileNotFoundError:
                # If execvp fails, try with full path
                os.execv(command[0], command)
        
        except Exception as e:
            logger.exception(f"Child process error: {e}")
            os._exit(1)
    
    else:
        # Parent process
        stdout_data = ""
        stderr_data = ""
        
        if capture_output:
            # Close write ends in parent
            os.close(stdout_pipe[1])
            os.close(stderr_pipe[1])
        
        if wait_for_completion:
            # Wait for child process to complete
            _, status = os.waitpid(pid, 0)
            success = os.WIFEXITED(status) and os.WEXITSTATUS(status) == 0
            
            if capture_output:
                # Read from pipes
                try:
                    # Read stdout
                    if sys.platform != 'win32':
                        # Use select for non-blocking read (Unix)
                        import select
                        while True:
                            ready, _, _ = select.select([stdout_pipe[0]], [], [], 0.1)
                            if not ready:
                                break
                            chunk = os.read(stdout_pipe[0], 4096)
                            if not chunk:
                                break
                            stdout_data += chunk.decode('utf-8', errors='ignore')
                    else:
                        # Windows: read directly
                        chunk = os.read(stdout_pipe[0], 4096)
                        while chunk:
                            stdout_data += chunk.decode('utf-8', errors='ignore')
                            chunk = os.read(stdout_pipe[0], 4096)
                except Exception as e:
                    logger.warning(f"Error reading stdout: {e}")
                
                try:
                    # Read stderr
                    if sys.platform != 'win32':
                        import select
                        while True:
                            ready, _, _ = select.select([stderr_pipe[0]], [], [], 0.1)
                            if not ready:
                                break
                            chunk = os.read(stderr_pipe[0], 4096)
                            if not chunk:
                                break
                            stderr_data += chunk.decode('utf-8', errors='ignore')
                    else:
                        chunk = os.read(stderr_pipe[0], 4096)
                        while chunk:
                            stderr_data += chunk.decode('utf-8', errors='ignore')
                            chunk = os.read(stderr_pipe[0], 4096)
                except Exception as e:
                    logger.warning(f"Error reading stderr: {e}")
                
                # Close read ends
                os.close(stdout_pipe[0])
                os.close(stderr_pipe[0])
            
            return success, stdout_data, stderr_data
        else:
            # Don't wait - return immediately (for background processes)
            return True, "", ""


def execute_command_background(command: List[str]) -> int:
    """
    Execute a command in the background (don't wait for completion).
    Returns the child process ID.
    """
    # Windows fallback
    if not HAS_FORK:
        import subprocess
        try:
            devnull = subprocess.DEVNULL
        except AttributeError:
            devnull = open(os.devnull, 'r+b')
        proc = subprocess.Popen(
            command,
            stdin=devnull,
            stdout=devnull,
            stderr=devnull
        )
        return proc.pid
    
    pid = os.fork()
    
    if pid == 0:
        # Child process - redirect to /dev/null to detach
        try:
            devnull = os.open(os.devnull, os.O_RDWR)
            os.dup2(devnull, sys.stdin.fileno())
            os.dup2(devnull, sys.stdout.fileno())
            os.dup2(devnull, sys.stderr.fileno())
            os.close(devnull)
            
            try:
                os.execvp(command[0], command)
            except FileNotFoundError:
                os.execv(command[0], command)
        except Exception as e:
            logger.exception(f"Background process error: {e}")
            os._exit(1)
    
    # Parent returns immediately with child PID
    return pid


def execute_with_pipe(command1: List[str], command2: List[str]) -> Tuple[bool, str, str]:
    """
    Execute two commands with a pipe between them (command1 | command2).
    Uses fork/exec/pipe system calls.
    
    Returns:
        Tuple of (success, stdout, stderr)
    """
    # Windows fallback
    if not HAS_FORK:
        import subprocess
        try:
            p1 = subprocess.Popen(command1, stdout=subprocess.PIPE)
            p2 = subprocess.Popen(command2, stdin=p1.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            p1.stdout.close()
            stdout, stderr = p2.communicate()
            return p2.returncode == 0, stdout.decode('utf-8', errors='ignore'), stderr.decode('utf-8', errors='ignore')
        except Exception as e:
            logger.exception(f"Pipe execution error: {e}")
            return False, "", str(e)
    
    # Create pipe
    pipe_fds = os.pipe()
    
    # Fork first child for command1
    pid1 = os.fork()
    
    if pid1 == 0:
        # First child: execute command1, write to pipe
        try:
            os.close(pipe_fds[0])  # Close read end
            os.dup2(pipe_fds[1], sys.stdout.fileno())  # Redirect stdout to pipe
            os.close(pipe_fds[1])
            
            try:
                os.execvp(command1[0], command1)
            except FileNotFoundError:
                os.execv(command1[0], command1)
        except Exception as e:
            logger.exception(f"First command error: {e}")
            os._exit(1)
    
    # Fork second child for command2
    pid2 = os.fork()
    
    if pid2 == 0:
        # Second child: execute command2, read from pipe
        try:
            os.close(pipe_fds[1])  # Close write end
            os.dup2(pipe_fds[0], sys.stdin.fileno())  # Redirect stdin from pipe
            os.close(pipe_fds[0])
            
            # Create pipe for capturing output
            output_pipe = os.pipe()
            os.close(output_pipe[0])
            os.dup2(output_pipe[1], sys.stdout.fileno())
            os.close(output_pipe[1])
            
            try:
                os.execvp(command2[0], command2)
            except FileNotFoundError:
                os.execv(command2[0], command2)
        except Exception as e:
            logger.exception(f"Second command error: {e}")
            os._exit(1)
    
    # Parent: close both ends of pipe, wait for children
    os.close(pipe_fds[0])
    os.close(pipe_fds[1])
    
    # Wait for both children
    os.waitpid(pid1, 0)
    _, status2 = os.waitpid(pid2, 0)
    
    success = os.WIFEXITED(status2) and os.WEXITSTATUS(status2) == 0
    return success, "", ""


def redirect_to_file(command: List[str], output_file: str, append: bool = False) -> Tuple[bool, str, str]:
    """
    Execute a command and redirect output to a file.
    Uses fork/exec/dup2 for redirection.
    
    Args:
        command: Command to execute
        output_file: File to write output to
        append: If True, append to file; otherwise overwrite
    
    Returns:
        Tuple of (success, stdout, stderr)
    """
    # Windows fallback
    if not HAS_FORK:
        import subprocess
        try:
            mode = 'a' if append else 'w'
            with open(output_file, mode) as f:
                result = subprocess.run(command, stdout=f, stderr=subprocess.PIPE, text=True, check=False)
            return result.returncode == 0, "", result.stderr
        except Exception as e:
            logger.exception(f"File redirection error: {e}")
            return False, "", str(e)
    
    # Open file for writing
    flags = os.O_WRONLY | os.O_CREAT
    if append:
        flags |= os.O_APPEND
    else:
        flags |= os.O_TRUNC
    
    try:
        file_fd = os.open(output_file, flags)
    except Exception as e:
        return False, "", f"Failed to open file: {e}"
    
    # Fork and execute
    pid = os.fork()
    
    if pid == 0:
        # Child: redirect stdout to file
        try:
            os.dup2(file_fd, sys.stdout.fileno())
            os.close(file_fd)
            
            try:
                os.execvp(command[0], command)
            except FileNotFoundError:
                os.execv(command[0], command)
        except Exception as e:
            logger.exception(f"Command execution error: {e}")
            os._exit(1)
    
    # Parent: wait for child
    _, status = os.waitpid(pid, 0)
    os.close(file_fd)
    
    success = os.WIFEXITED(status) and os.WEXITSTATUS(status) == 0
    return success, "", ""

