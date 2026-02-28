# Download Script v5.1

import subprocess
import time

class DownloadManager:
    def __init__(self, url, output):
        self.url = url
        self.output = output
        self.connections = 16
        self.chunk_size = "5M"
        self.concurrent_fragments = 12
        self.buffer_size = "32K"
        self.start_time = None

    def start_timer(self):
        self.start_time = time.time()

    def speed_monitor(self):
        elapsed_time = time.time() - self.start_time
        print(f"Elapsed Time: {elapsed_time:.2f} seconds")

    def download(self):
        self.start_timer()
        print(f"Starting download of {self.url}...")
        command = [
            'aria2c',
            f'--max-connection-per-server={self.connections}',
            f'--split={self.concurrent_fragments}',
            f'--min-split-size={self.chunk_size}',
            f'--max-concurrent-downloads={self.connections}',
            f'--buffer-size={self.buffer_size}',
            '--enable-http-pipelining',
            '--enable-async-dns',
            self.url,
            '-d', self.output
        ]
        subprocess.call(command)
        self.speed_monitor()

if __name__ == '__main__':
    downloader = DownloadManager('http://example.com/file.zip', './downloads')
    downloader.download()