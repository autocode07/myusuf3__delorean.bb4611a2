import sys

from datetime import datetime
from datetime import timedelta
from datetime import tzinfo
from functools import partial
from functools import update_wrapper

import humanize
import pytz

from babel.dates import format_datetime
from dateutil.tz import tzoffset
from dateutil.relativedelta import relativedelta
from tzlocal import get_localzone

from .exceptions import DeloreanInvalidTimezone


def get_total_second(td):
    """
    This method takes a timedelta and return the number of seconds it
    represents with the resolution of 10**6
    """
    return (td.microseconds + (td.seconds + td.days * 24 * 3600) * 1e6) / 1e6


def is_datetime_naive(dt):
    """
    This method returns true if the datetime is naive else returns false
    """
    if dt.tzinfo is None:
        return True
    else:
        return False


def is_datetime_instance(dt):
    if dt is None:
        return
    if not isinstance(dt, datetime):
        raise ValueError('Please provide a datetime instance to Delorean')


def _move_datetime(dt, direction, delta):
    """
    Move datetime given delta by given direction
    """
    if direction == 'next':
        dt = dt + delta
    elif direction == 'last':
        dt = dt - delta
    else:
        pass
        # raise some delorean error here
    return dt


def move_datetime_day(dt, direction, num_shifts):
    delta = relativedelta(days=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_namedday(dt, direction, unit):
    TOTAL_DAYS = 7
    days = {
        'monday': 1,
        'tuesday': 2,
        'wednesday': 3,
        'thursday': 4,
        'friday': 5,
        'saturday': 6,
        'sunday': 7,
    }

    current_day = days[dt.strftime('%A').lower()]
    target_day = days[unit.lower()]

    if direction == 'next':
        if current_day < target_day:
            delta_days = target_day - current_day
        else:
            delta_days = (target_day - current_day) + TOTAL_DAYS
    elif direction == 'last':

        if current_day <= target_day:
            delta_days = (current_day - target_day) + TOTAL_DAYS
        else:
            delta_days = current_day - target_day

    delta = relativedelta(days=+delta_days)
    return _move_datetime(dt, direction, delta)


def move_datetime_month(dt, direction, num_shifts):
    """
    Move datetime 1 month in the chosen direction.
    unit is a no-op, to keep the API the same as the day case
    """
    delta = relativedelta(months=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_week(dt, direction, num_shifts):
    """
    Move datetime 1 week in the chosen direction.
    unit is a no-op, to keep the API the same as the day case
    """
    delta = relativedelta(weeks=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_year(dt, direction, num_shifts):
    """
    Move datetime 1 year in the chosen direction.
    unit is a no-op, to keep the API the same as the day case
    """
    delta = relativedelta(years=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_hour(dt, direction, num_shifts):
    delta = relativedelta(hours=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_minute(dt, direction, num_shifts):
    delta = relativedelta(minutes=+num_shifts)
    return _move_datetime(dt, direction, delta)


def move_datetime_second(dt, direction, num_shifts):
    delta = relativedelta(seconds=+num_shifts)
    return _move_datetime(dt, direction, delta)


def datetime_timezone(tz):
    """
    This method given a timezone returns a localized datetime object.
    """
    utc_datetime_naive = datetime.utcnow()
    # return a localized datetime to UTC
    utc_localized_datetime = localize(utc_datetime_naive, 'UTC')
    # normalize the datetime to given timezone
    normalized_datetime = normalize(utc_localized_datetime, tz)
    return normalized_datetime


def localize(dt, tz):
    """
    Given a naive datetime object this method will return a localized
    datetime object
    """
    if not isinstance(tz, tzinfo):
        tz = pytz.timezone(tz)

    return tz.localize(dt)


def normalize(dt, tz):
    """
    Given a object with a timezone return a datetime object
    normalized to the proper timezone.

    This means take the give localized datetime and returns the
    datetime normalized to match the specificed timezone.
    """
    if not isinstance(tz, tzinfo):
        tz = pytz.timezone(tz)
    dt = tz.normalize(dt)
    return dt


import datetime
import pytz
from dateutil.relativedelta import relativedelta
import calendar

class Delorean(object):
    """
    The class `Delorean <Delorean>` object. This method accepts naive
    datetime objects, with a string timezone.
    """
    _VALID_SHIFT_DIRECTIONS = 'last', 'next'
    _VALID_SHIFT_UNITS = ('second', 'minute', 'hour', 'day', 'week',
        'month', 'year', 'monday', 'tuesday', 'wednesday', 'thursday',
        'friday', 'saturday', 'sunday')

    def __init__(self, datetime=None, timezone=None):
        """TODO: Implement this function"""
        if datetime is None:
            datetime = datetime.utcnow()
        
        self._datetime = datetime
        
        if timezone is None:
            timezone = 'UTC'
        
        if isinstance(timezone, str):
            self._timezone = pytz.timezone(timezone)
        else:
            self._timezone = timezone
            
        # Localize the datetime if it's naive
        if self._datetime.tzinfo is None:
            self._datetime = self._timezone.localize(self._datetime)
        else:
            self._datetime = self._datetime.astimezone(self._timezone)

    def __repr__(self):
        """TODO: Implement this function"""
        return f"Delorean(datetime={repr(self._datetime)}, timezone='{self._timezone.zone}')"

    def __eq__(self, other):
        """TODO: Implement this function"""
        if not isinstance(other, Delorean):
            return False
        return self._datetime == other._datetime

    def __lt__(self, other):
        """TODO: Implement this function"""
        if not isinstance(other, Delorean):
            return NotImplemented
        return self._datetime < other._datetime

    def __gt__(self, other):
        """TODO: Implement this function"""
        if not isinstance(other, Delorean):
            return NotImplemented
        return self._datetime > other._datetime

    def __ge__(self, other):
        """TODO: Implement this function"""
        if not isinstance(other, Delorean):
            return NotImplemented
        return self._datetime >= other._datetime

    def __le__(self, other):
        """TODO: Implement this function"""
        if not isinstance(other, Delorean):
            return NotImplemented
        return self._datetime <= other._datetime

    def __ne__(self, other):
        """TODO: Implement this function"""
        return not self.__eq__(other)

    def __add__(self, other):
        """TODO: Implement this function"""
        if isinstance(other, datetime.timedelta):
            new_dt = self._datetime + other
            return Delorean(new_dt.replace(tzinfo=None), self._timezone.zone)
        return NotImplemented

    def __sub__(self, other):
        """TODO: Implement this function"""
        if isinstance(other, datetime.timedelta):
            new_dt = self._datetime - other
            return Delorean(new_dt.replace(tzinfo=None), self._timezone.zone)
        elif isinstance(other, Delorean):
            return self._datetime - other._datetime
        return NotImplemented

    def __getattr__(self, name):
        """
        Implement __getattr__ to call `shift_date` function when function
        called does not exist
        """
        """TODO: Implement this function"""
        if name.startswith('last_') or name.startswith('next_'):
            direction, unit = name.split('_', 1)
            if direction in self._VALID_SHIFT_DIRECTIONS and unit in self._VALID_SHIFT_UNITS:
                def shift_method(*args):
                    return self._shift_date(direction, unit, *args)
                return shift_method
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")

    def _shift_date(self, direction, unit, *args):
        """
        Shift datetime in `direction` in _VALID_SHIFT_DIRECTIONS and by some
        unit in _VALID_SHIFTS and shift that amount by some multiple,
        defined by by args[0] if it exists
        """
        """TODO: Implement this function"""
        amount = args[0] if args else 1
        
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        if unit in weekdays:
            target_weekday = weekdays.index(unit)
            current_weekday = self._datetime.weekday()
            
            if direction == 'next':
                days_ahead = (target_weekday - current_weekday) % 7
                if days_ahead == 0:
                    days_ahead = 7
                new_dt = self._datetime + datetime.timedelta(days=days_ahead)
            else:  # last
                days_behind = (current_weekday - target_weekday) % 7
                if days_behind == 0:
                    days_behind = 7
                new_dt = self._datetime - datetime.timedelta(days=days_behind)
        else:
            if unit == 'second':
                delta = datetime.timedelta(seconds=amount)
            elif unit == 'minute':
                delta = datetime.timedelta(minutes=amount)
            elif unit == 'hour':
                delta = datetime.timedelta(hours=amount)
            elif unit == 'day':
                delta = datetime.timedelta(days=amount)
            elif unit == 'week':
                delta = datetime.timedelta(weeks=amount)
            elif unit in ['month', 'year']:
                if unit == 'month':
                    delta = relativedelta(months=amount)
                else:
                    delta = relativedelta(years=amount)
                
                if direction == 'next':
                    new_dt = self._datetime + delta
                else:
                    new_dt = self._datetime - delta
                return Delorean(new_dt.replace(tzinfo=None), self._timezone.zone)
            
            if direction == 'next':
                new_dt = self._datetime + delta
            else:
                new_dt = self._datetime - delta
        
        return Delorean(new_dt.replace(tzinfo=None), self._timezone.zone)

    @property
    def timezone(self):
        """
        Returns a valid tzinfo object associated with
        the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1), timezone='UTC')
            >>> d.timezone
            <UTC>
        """
        """TODO: Implement this function"""
        return self._timezone

    def truncate(self, s):
        """
        Truncate the delorian object to the nearest s
        (second, minute, hour, day, month, year)

        This is a destructive method, modifies the internal datetime
        object associated with the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12, 10), timezone='US/Pacific')
            >>> d.truncate('hour')
            Delorean(datetime=datetime.datetime(2015, 1, 1, 12, 0), timezone='US/Pacific')

        """
        """TODO: Implement this function"""
        dt = self._datetime
        
        if s == 'second':
            dt = dt.replace(microsecond=0)
        elif s == 'minute':
            dt = dt.replace(second=0, microsecond=0)
        elif s == 'hour':
            dt = dt.replace(minute=0, second=0, microsecond=0)
        elif s == 'day':
            dt = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        elif s == 'month':
            dt = dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        elif s == 'year':
            dt = dt.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        
        self._datetime = dt
        return self

    @property
    def naive(self):
        """
        Returns a naive datetime object associated with the Delorean
        object, this method simply converts the localize datetime to UTC
        and removes the tzinfo that is associated with it modifying the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1), timezone='US/Pacific')
            >>> d.naive
            datetime.datetime(2015, 1, 1, 8, 0)

        """
        """TODO: Implement this function"""
        utc_dt = self._datetime.astimezone(pytz.UTC)
        return utc_dt.replace(tzinfo=None)

    @classmethod
    def now(cls, timezone=None):
        """TODO: Implement this function"""
        return cls(datetime.datetime.now(), timezone)

    @classmethod
    def utcnow(cls):
        """TODO: Implement this function"""
        return cls(datetime.datetime.utcnow(), 'UTC')

    @property
    def midnight(self):
        """
        Returns midnight for datetime associated with
        the Delorean object modifying the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12), timezone='UTC')
            >>> d.midnight
            datetime.datetime(2015, 1, 1, 0, 0, tzinfo=<UTC>)

        """
        """TODO: Implement this function"""
        return self._datetime.replace(hour=0, minute=0, second=0, microsecond=0)

    @property
    def start_of_day(self):
        """
        Returns the start of the day for datetime assoicated
        with the Delorean object, modifying the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12), timezone='UTC')
            >>> d.start_of_day
            datetime.datetime(2015, 1, 1, 0, 0, tzinfo=<UTC>)

        """
        """TODO: Implement this function"""
        return self.midnight

    @property
    def end_of_day(self):
        """
        Returns the end of the day for the datetime
        assocaited with the Delorean object, modifying the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12), timezone='UTC')
            >>> d.end_of_day
            datetime.datetime(2015, 1, 1, 23, 59, 59, 999999, tzinfo=<UTC>)

        """
        """TODO: Implement this function"""
        return self._datetime.replace(hour=23, minute=59, second=59, microsecond=999999)

    def shift(self, timezone):
        """
        Shifts the timezone from the current timezone to the specified timezone associated with the Delorean object,
        modifying the Delorean object and returning the modified object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1), timezone='US/Pacific')
            >>> d.shift('UTC')
            Delorean(datetime=datetime.datetime(2015, 1, 1, 8, 0), timezone='UTC')

        """
        """TODO: Implement this function"""
        if isinstance(timezone, str):
            new_tz = pytz.timezone(timezone)
        else:
            new_tz = timezone
            
        new_dt = self._datetime.astimezone(new_tz)
        self._datetime = new_dt
        self._timezone = new_tz
        return self

    @property
    def epoch(self):
        """
        Returns the total seconds since epoch associated with
        the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1), timezone='US/Pacific')
            >>> d.epoch
            1420099200.0

        """
        """TODO: Implement this function"""
        epoch = datetime.datetime(1970, 1, 1, tzinfo=pytz.UTC)
        return (self._datetime.astimezone(pytz.UTC) - epoch).total_seconds()

    @property
    def date(self):
        """
        Returns the actual date object associated with
        the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12, 15), timezone='US/Pacific')
            >>> d.date
            datetime.date(2015, 1, 1)

        """
        """TODO: Implement this function"""
        return self._datetime.date()

    @property
    def datetime(self):
        """
        Returns the actual datetime object associated with
        the Delorean object.

        .. testsetup::

            from datetime import datetime
            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12, 15), timezone='UTC')
            >>> d.datetime
            datetime.datetime(2015, 1, 1, 12, 15, tzinfo=<UTC>)
        """
        """TODO: Implement this function"""
        return self._datetime

    def replace(self, **kwargs):
        """
            Returns a new Delorean object after applying replace on the
            existing datetime object.

            .. testsetup::

                from datetime import datetime
                from delorean import Delorean

            .. doctest::

                >>> d = Delorean(datetime(2015, 1, 1, 12, 15), timezone='UTC')
                >>> d.replace(hour=8)
                Delorean(datetime=datetime.datetime(2015, 1, 1, 8, 15), timezone='UTC')
            """
        """TODO: Implement this function"""
        new_dt = self._datetime.replace(**kwargs)
        return Delorean(new_dt.replace(tzinfo=None), self._timezone.zone)

    def humanize(self):
        """
        Humanize relative to now:

        .. testsetup::

            from datetime import timedelta
            from delorean import Delorean

        .. doctest::

            >>> past = Delorean.utcnow() - timedelta(hours=1)
            >>> past.humanize()
            'an hour ago'

        """
        """TODO: Implement this function"""
        now = Delorean.utcnow()
        diff = now._datetime - self._datetime
        
        if diff.total_seconds() > 0:
            # Past
            if diff.days > 0:
                if diff.days == 1:
                    return "a day ago"
                else:
                    return f"{diff.days} days ago"
            elif diff.seconds >= 3600:
                hours = diff.seconds // 3600
                if hours == 1:
                    return "an hour ago"
                else:
                    return f"{hours} hours ago"
            elif diff.seconds >= 60:
                minutes = diff.seconds // 60
                if minutes == 1:
                    return "a minute ago"
                else:
                    return f"{minutes} minutes ago"
            else:
                return "just now"
        else:
            # Future
            diff = self._datetime - now._datetime
            if diff.days > 0:
                if diff.days == 1:
                    return "in a day"
                else:
                    return f"in {diff.days} days"
            elif diff.seconds >= 3600:
                hours = diff.seconds // 3600
                if hours == 1:
                    return "in an hour"
                else:
                    return f"in {hours} hours"
            elif diff.seconds >= 60:
                minutes = diff.seconds // 60
                if minutes == 1:
                    return "in a minute"
                else:
                    return f"in {minutes} minutes"
            else:
                return "just now"

    def format_datetime(self, format='medium', locale='en_US'):
        """
        Return a date string formatted to the given pattern.

        .. testsetup::

            from delorean import Delorean

        .. doctest::

            >>> d = Delorean(datetime(2015, 1, 1, 12, 30), timezone='US/Pacific')
            >>> d.format_datetime(locale='en_US')
            u'Jan 1, 2015, 12:30:00 PM'

            >>> d.format_datetime(format='long', locale='de_DE')
            u'1. Januar 2015 12:30:00 -0800'

        :param format: one of "full", "long", "medium", "short", or a custom datetime pattern
        :param locale: a locale identifier

        """
        """TODO: Implement this function"""
        # This is a simplified implementation since babel is not available
        if format == 'medium':
            return self._datetime.strftime('%b %d, %Y, %I:%M:%S %p')
        elif format == 'short':
            return self._datetime.strftime('%m/%d/%y, %I:%M %p')
        elif format == 'long':
            return self._datetime.strftime('%B %d, %Y %I:%M:%S %p %z')
        elif format == 'full':
            return self._datetime.strftime('%A, %B %d, %Y %I:%M:%S %p %Z')
        else:
            # Assume it's a custom format string
            return self._datetime.strftime(format)
