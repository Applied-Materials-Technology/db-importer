import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import numpy as np

from dbimporter.check_structure import Check


class Watcher:

    """
        Watches the specified directory for new files
    """

    def __init__(self, 
                 watch_path: Path,
                 checkopts: None):


        self.watch_path = watch_path
        self.checkopts = checkopts
        self.observer = Observer()



    def run(self):

        """
            Start running the handler that will look for incoming files
        """

        event_handler = Handler(self.checkopts)
        self.watch_path = self.watch_path
        self.observer.schedule(event_handler, self.watch_path, recursive = True)
        self.observer.start()

        try:
            while True:
                time.sleep(5)
                print("waiting for file...")
        except:
            self.observer.stop()
            print("Observer Stopped")

        self.observer.join()


class Handler(FileSystemEventHandler):

    """
        Decide what to do when certain events are detected in the watched directory
    """

    def __init__(self,
                 checkopts): 
        
        self.checkopts = checkopts


    def on_any_event(self,event):

        if event.is_directory:

            return None

        if event.event_type == 'created':

            print("Watchdog received created event - % s." % event.src_path)

        elif event.event_type == 'modified':

            print("Watchdog received modified event - % s." % event.src_path)

            
            event_decider(event)
            

def event_decider(event, retries=0, max_retries=3):

    """
        Attempts to check file when it is detected and able to be read

        Parameters
        ----------

            event : 
                Details of the watchdog event that has been detected
            retries : int
                Number of retry attempts already made for this event
            max_retries : int
                Maximum number of retry attempts before giving up
    """

    print("Attempting to open file...")

    try:
        Check(filename=event.src_path, automatic_start=True)

    except Exception as e:
        print(f"Failed to check file {event.src_path}: {e}")
        if retries < max_retries:
            print(f"Retrying in 5 seconds... (attempt {retries + 1}/{max_retries})")
            time.sleep(5)
            event_decider(event, retries + 1, max_retries)
        else:
            print(f"Giving up on {event.src_path} after {max_retries} attempts")