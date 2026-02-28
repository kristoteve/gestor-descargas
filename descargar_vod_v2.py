# Optimized Implementation for Faster Downloads

"""
This is the optimized version of descargar_vod_v2.py
Improvements are added to enhance download speeds.
"""

import requests
import threading

class Downloader:
    def __init__(self, url):
        self.url = url

    def download_chunk(self, start, end, chunk_num):
        headers = {'Range': f'bytes={start}-{end}'}
        response = requests.get(self.url, headers=headers, stream=True)
        # Logic to save the chunk to a file or a buffer goes here
        print(f'Downloaded chunk {chunk_num} from {start} to {end}')

    def start_download(self, num_chunks=4):
        response = requests.head(self.url)
        file_size = int(response.headers['Content-Length'])
        chunk_size = file_size // num_chunks

        threads = []
        for i in range(num_chunks):
            start = i * chunk_size
            end = start + chunk_size - 1 if i < num_chunks - 1 else file_size - 1
            thread = threading.Thread(target=self.download_chunk, args=(start, end, i))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()
        print('Download completed!')

# Example usage
if __name__ == '__main__':
    url = 'http://example.com/samplefile.zip'  # Replace with your file URL
    downloader = Downloader(url)
    downloader.start_download()