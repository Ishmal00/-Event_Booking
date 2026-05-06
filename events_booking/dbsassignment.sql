CREATE DATABASE EventMasterDB;
GO

USE EventMasterDB;
GO

CREATE TABLE AllEvents_ (
    eid INT PRIMARY KEY,
    ename VARCHAR(100),
    edate DATE,
    evenue VARCHAR(100),
    seats_total INT
);

CREATE TABLE AllSeats_ (
    sid INT PRIMARY KEY,
    eid INT FOREIGN KEY REFERENCES AllEvents(eid) ON DELETE CASCADE,
    snumber VARCHAR(10),
    sstatus VARCHAR(20) DEFAULT 'Available'
);

CREATE TABLE AllBookings_ (
    bid INT PRIMARY KEY,
    eid INT FOREIGN KEY REFERENCES AllEvents(eid),
    sid INT FOREIGN KEY REFERENCES AllSeats(sid),
    uname VARCHAR(100),
    btime DATETIME DEFAULT CURRENT_TIMESTAMP
);
GO


INSERT INTO AllEvents VALUES (1, 'Tech Fest', '2026-06-15', 'Main Hall', 50);
INSERT INTO AllSeats VALUES (1, 1, 'A1', 'Available');
INSERT INTO AllSeats VALUES (2, 1, 'A2', 'Available');
GO


CREATE FUNCTION dbo.CheckAvailable_(@event_id INT)
RETURNS INT
AS
BEGIN
    RETURN (SELECT COUNT(*) FROM AllSeats WHERE eid = @event_id AND sstatus = 'Available');
END;
GO

UPDATE AllSeats SET sstatus = 'Available';

UPDATE AllSeats 
SET sstatus = 'Booked' 
WHERE sid IN (SELECT sid FROM AllBookings);

UPDATE AllSeats SET sstatus = 'Available';
GO

SELECT * FROM AllBookings;
GO


UPDATE AllSeats
SET sstatus = 'Booked'
WHERE sid = 1;

SELECT * FROM AllSeats;
GO



DELETE FROM AllBookings
WHERE bid = 2;

UPDATE AllSeats
SET sstatus = 'Available'
WHERE sid = 2;

SELECT * FROM AllBookings;
SELECT * FROM AllSeats;
GO





SELECT SUM(seats_total) AS Total_Seats
FROM AllEvents;

SELECT COUNT(*) AS Total_Bookings
FROM AllBookings;

SELECT COUNT(*) AS Available_Seats
FROM AllSeats
WHERE sstatus = 'Available';

SELECT COUNT(*) AS Booked_Seats
FROM AllSeats
WHERE sstatus = 'Booked';




SELECT dbo.CheckAvailable(1) AS Available_Seats_Event1;
SELECT dbo.CheckAvailable(2) AS Available_Seats_Event2;
GO



CREATE TRIGGER trg_BookSeat
ON AllBookings
AFTER INSERT
AS
BEGIN
    UPDATE AllSeats
    SET sstatus = 'Booked'
    WHERE sid IN (SELECT sid FROM inserted);
END;
GO


CREATE TRIGGER trg_CancelSeat
ON AllBookings
AFTER DELETE
AS
BEGIN
    UPDATE AllSeats
    SET sstatus = 'Available'
    WHERE sid IN (SELECT sid FROM deleted);
END;
GO


INSERT INTO AllBookings (bid, eid, sid, uname) VALUES (3, 2, 4, 'Ahmed');
SELECT * FROM AllSeats; 
GO
DELETE FROM AllBookings WHERE bid = 3;
SELECT * FROM AllSeats; 
GO